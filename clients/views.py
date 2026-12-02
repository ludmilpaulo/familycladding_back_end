from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from invoices.models import Invoice
from invoices.serializers import InvoiceSerializer

from .models import Appointment, ClientInquiry, ClientProfile, ClientProject
from .serializers import (
    AppointmentSerializer,
    ClientInquirySerializer,
    ClientProfileSerializer,
    ClientProjectSerializer,
    ClientUserListSerializer,
    EmailTokenObtainPairSerializer,
    GoogleAuthSerializer,
    RegisterSerializer,
)

User = get_user_model()


def tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
        "user": {
            "id": user.id,
            "email": user.email,
            "name": user.get_full_name() or user.first_name or user.username,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
        },
    }


def ensure_client_profile(user, **defaults):
    profile, _ = ClientProfile.objects.get_or_create(user=user, defaults=defaults)
    return profile


class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code != 200:
            return response
        username = request.data.get("username") or ""
        user = User.objects.filter(username__iexact=username).first()
        if not user and "@" in username:
            user = User.objects.filter(email__iexact=username).first()
        if user:
            ensure_client_profile(user)
            data = response.data
            data["user"] = {
                "id": user.id,
                "email": user.email,
                "name": user.get_full_name() or user.first_name or user.username,
                "is_staff": user.is_staff,
                "is_superuser": user.is_superuser,
            }
            response.data = data
        return response


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = serializer.save()
    return Response(tokens_for_user(user), status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
def google_auth(request):
    serializer = GoogleAuthSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    token = serializer.validated_data["id_token"]
    client_id = getattr(settings, "GOOGLE_CLIENT_ID", "") or ""
    if not client_id:
        return Response(
            {"detail": "Google sign-in is not configured on the server."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    try:
        from google.oauth2 import id_token
        from google.auth.transport import requests as google_requests

        idinfo = id_token.verify_oauth2_token(
            token, google_requests.Request(), client_id
        )
    except Exception:
        return Response({"detail": "Invalid Google token."}, status=status.HTTP_400_BAD_REQUEST)

    email = (idinfo.get("email") or "").strip().lower()
    sub = idinfo.get("sub")
    name = (idinfo.get("name") or "").strip()
    if not email or not sub:
        return Response(
            {"detail": "Google account email is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = User.objects.filter(email__iexact=email).first()
    if not user:
        user = User.objects.filter(username__iexact=email).first()

    if user:
        profile = ensure_client_profile(user)
        if not profile.google_sub:
            profile.google_sub = sub
            profile.save(update_fields=["google_sub"])
        if name and not user.first_name:
            user.first_name = name[:150]
            user.save(update_fields=["first_name"])
    else:
        user = User.objects.create_user(
            username=email,
            email=email,
            password=get_random_string(32),
            first_name=name[:150],
        )
        ClientProfile.objects.create(user=user, google_sub=sub)

    return Response(tokens_for_user(user))


class MeView(generics.RetrieveUpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientProfileSerializer

    def get_object(self):
        return ensure_client_profile(self.request.user)


class MyProjectsView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientProjectSerializer

    def get_queryset(self):
        return ClientProject.objects.filter(client=self.request.user)


class MyInquiriesView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientInquirySerializer

    def get_queryset(self):
        return ClientInquiry.objects.filter(client=self.request.user)

    def perform_create(self, serializer):
        serializer.save(client=self.request.user, status="open", admin_reply="")


class MyAppointmentsView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        return Appointment.objects.filter(client=self.request.user)

    def perform_create(self, serializer):
        serializer.save(client=self.request.user, status="pending", response_note="")


class MyInvoicesView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = InvoiceSerializer

    def get_queryset(self):
        email = (self.request.user.email or self.request.user.username or "").strip()
        return (
            Invoice.objects.prefetch_related("items")
            .filter(client_email__iexact=email)
            .exclude(status__in=["draft", "cancelled"])
            .order_by("-created_at")
        )


# --- Admin ---


class AdminClientUserList(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientUserListSerializer

    def get_queryset(self):
        return User.objects.filter(client_profile__isnull=False).select_related(
            "client_profile"
        )


class AdminClientProjectListCreate(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientProjectSerializer
    queryset = ClientProject.objects.select_related("client").all()


class AdminClientProjectDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientProjectSerializer
    queryset = ClientProject.objects.select_related("client").all()


class AdminAppointmentListCreate(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AppointmentSerializer
    queryset = Appointment.objects.select_related("client").all()


class AdminAppointmentDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = AppointmentSerializer
    queryset = Appointment.objects.select_related("client").all()


class AdminInquiryList(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientInquirySerializer
    queryset = ClientInquiry.objects.select_related("client").all()


class AdminInquiryDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ClientInquirySerializer
    queryset = ClientInquiry.objects.select_related("client").all()
