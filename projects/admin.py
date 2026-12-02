from django.contrib import admin

from .models import Project, ProjectImage


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ("id", "image")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "start_date", "end_date", "robots_index")
    search_fields = ("name", "slug", "seo_title", "focus_keyword")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("pictures",)
    fieldsets = (
        (None, {"fields": ("name", "slug", "description", "start_date", "end_date", "pictures")}),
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
