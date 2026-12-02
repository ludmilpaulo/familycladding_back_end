from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "price", "robots_index")
    search_fields = ("title", "slug", "seo_title", "focus_keyword")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "logo", "description", "price")}),
        (
            "SEO",
            {
                "fields": (
                    "seo_title",
                    "meta_description",
                    "focus_keyword",
                    "related_keywords",
                    "og_image",
                    "canonical_url",
                    "robots_index",
                    "robots_follow",
                    "locale_status",
                    "locale_seo",
                )
            },
        ),
    )
