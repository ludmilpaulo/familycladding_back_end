from django.db import models


class SiteSEOSettings(models.Model):
    """Singleton-style global SEO configuration."""

    site_name = models.CharField(max_length=120, default="Family Cladding")
    default_title_template = models.CharField(
        max_length=120,
        default="%s | Family Cladding",
    )
    default_meta_description = models.CharField(
        max_length=160,
        default=(
            "Family Cladding delivers premium stone cladding, natural stone building, "
            "gabions, tiling, and construction craftsmanship worldwide."
        ),
    )
    default_og_image = models.ImageField(upload_to="seo/og/", blank=True, null=True)
    google_site_verification = models.CharField(max_length=120, blank=True)
    bing_site_verification = models.CharField(max_length=120, blank=True)
    ga_measurement_id = models.CharField(max_length=40, blank=True)
    gtm_id = models.CharField(max_length=40, blank=True)
    indexing_enabled = models.BooleanField(
        default=True,
        help_text="Disable to force noindex across public pages (staging).",
    )
    include_blog_in_sitemap = models.BooleanField(default=True)
    include_services_in_sitemap = models.BooleanField(default=True)
    include_projects_in_sitemap = models.BooleanField(default=True)
    require_seo_on_publish = models.BooleanField(
        default=True,
        help_text="Block publishing blog posts missing critical SEO fields.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site SEO settings"
        verbose_name_plural = "Site SEO settings"

    def __str__(self):
        return "Site SEO settings"

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class SitePageSEO(models.Model):
    """Editable SEO for static marketing routes."""

    LOCALES = (
        ("en", "English"),
        ("pt", "Portuguese"),
        ("fr", "French"),
        ("es", "Spanish"),
    )

    page_key = models.CharField(
        max_length=64,
        help_text="Stable key: home, about, services, projects, contact, faq, blog, privacy, terms",
    )
    locale = models.CharField(max_length=8, choices=LOCALES, default="en")
    path = models.CharField(max_length=200, help_text="Path after locale, e.g. /about")
    seo_title = models.CharField(max_length=70, blank=True)
    meta_description = models.CharField(max_length=160, blank=True)
    focus_keyword = models.CharField(max_length=100, blank=True)
    og_image = models.ImageField(upload_to="seo/og/", blank=True, null=True)
    canonical_url = models.URLField(blank=True)
    robots_index = models.BooleanField(default=True)
    robots_follow = models.BooleanField(default=True)
    locale_ready = models.BooleanField(
        default=True,
        help_text="Include this locale version in sitemap when ready.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("page_key", "locale")
        ordering = ["page_key", "locale"]

    def __str__(self):
        return f"{self.page_key} [{self.locale}]"
