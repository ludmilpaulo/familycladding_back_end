from rest_framework import serializers

from .models import SitePageSEO, SiteSEOSettings


class SiteSEOSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSEOSettings
        fields = "__all__"


class SitePageSEOSerializer(serializers.ModelSerializer):
    class Meta:
        model = SitePageSEO
        fields = "__all__"
