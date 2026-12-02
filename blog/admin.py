from django.contrib import admin

from .models import BlogPost


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "status", "published_at", "robots_index")
    list_filter = ("status", "robots_index")
    search_fields = ("title", "slug", "seo_title", "focus_keyword")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "excerpt", "body", "status", "published_at", "author_name")}),
        ("Media", {"fields": ("featured_image", "featured_image_alt")}),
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
