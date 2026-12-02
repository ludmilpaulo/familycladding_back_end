from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Appointment, ClientInquiry, ClientProfile, ClientProject

User = get_user_model()


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Accept email or username for client/admin login."""

    def validate(self, attrs):
        username = attrs.get("username") or ""
        if "@" in username:
            user = User.objects.filter(email__iexact=username).first()
            if user:
                attrs["username"] = user.get_username()
        return super().validate(attrs)


class ClientProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    name = serializers.CharField(source="user.first_name", required=False, allow_blank=True)
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = ClientProfile
        fields = [
            "id",
            "email",
            "username",
            "name",
            "phone",
            "company",
            "google_sub",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "email", "username", "google_sub", "created_at", "updated_at"]

    def update(self, instance, validated_data):
        user_data = validated_data.pop("user", {})
        name = user_data.get("first_name")
        if name is not None:
            instance.user.first_name = name
            instance.user.save(update_fields=["first_name"])
        return super().update(instance, validated_data)


class ClientUserListSerializer(serializers.ModelSerializer):
    profile_id = serializers.IntegerField(source="client_profile.id", read_only=True)
    phone = serializers.CharField(source="client_profile.phone", read_only=True)
    company = serializers.CharField(source="client_profile.company", read_only=True)
    name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "email", "username", "name", "phone", "company", "profile_id", "date_joined"]

    def get_name(self, obj):
        return obj.get_full_name() or obj.first_name or obj.username


class ClientProjectSerializer(serializers.ModelSerializer):
    client = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False)
    client_email = serializers.EmailField(source="client.email", read_only=True)
    client_name = serializers.SerializerMethodField()

    class Meta:
        model = ClientProject
        fields = [
            "id",
            "client",
            "client_email",
            "client_name",
            "title",
            "description",
            "status",
            "progress_percent",
            "location",
            "updates",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def get_client_name(self, obj):
        return obj.client.get_full_name() or obj.client.first_name or obj.client.email

    def validate_progress_percent(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Progress must be between 0 and 100.")
        return value


class AppointmentSerializer(serializers.ModelSerializer):
    client = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False)
    client_email = serializers.EmailField(source="client.email", read_only=True)
    client_name = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            "id",
            "client",
            "client_email",
            "client_name",
            "preferred_date",
            "preferred_time",
            "service_interest",
            "notes",
            "status",
            "response_note",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        # Clients cannot set status/response when creating from the portal.
        if request and not request.user.is_staff and request.method == "POST":
            self.fields["status"].read_only = True
            self.fields["response_note"].read_only = True

    def get_client_name(self, obj):
        return obj.client.get_full_name() or obj.client.first_name or obj.client.email


class ClientInquirySerializer(serializers.ModelSerializer):
    client = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), required=False)
    client_email = serializers.EmailField(source="client.email", read_only=True)
    client_name = serializers.SerializerMethodField()

    class Meta:
        model = ClientInquiry
        fields = [
            "id",
            "client",
            "client_email",
            "client_name",
            "subject",
            "message",
            "status",
            "admin_reply",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and not request.user.is_staff and request.method == "POST":
            self.fields["status"].read_only = True
            self.fields["admin_reply"].read_only = True

    def get_client_name(self, obj):
        return obj.client.get_full_name() or obj.client.first_name or obj.client.email


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phone = serializers.CharField(max_length=40, required=False, allow_blank=True)
    company = serializers.CharField(max_length=200, required=False, allow_blank=True)

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(
            username__iexact=email
        ).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return email

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        email = validated_data["email"]
        name = (validated_data.get("name") or "").strip()
        user = User.objects.create_user(
            username=email,
            email=email,
            password=validated_data["password"],
            first_name=name[:150],
        )
        ClientProfile.objects.create(
            user=user,
            phone=(validated_data.get("phone") or "").strip(),
            company=(validated_data.get("company") or "").strip(),
        )
        return user


class GoogleAuthSerializer(serializers.Serializer):
    id_token = serializers.CharField()
