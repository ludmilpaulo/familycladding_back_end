from django.contrib import admin

from .models import SitePageSEO, SiteSEOSettings


@admin.register(SiteSEOSettings)
class SiteSEOSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not SiteSEOSettings.objects.exists()


@admin.register(SitePageSEO)
class SitePageSEOAdmin(admin.ModelAdmin):
    list_display = ("page_key", "locale", "seo_title", "locale_ready", "robots_index")
    list_filter = ("locale", "locale_ready", "robots_index")
    search_fields = ("page_key", "seo_title", "path")
