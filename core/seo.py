from django.db import models
from django.utils.text import slugify


class SEOFieldsMixin(models.Model):
    """Reusable SEO fields for indexable content entities."""

    slug = models.SlugField(max_length=220, unique=True, blank=True, null=True)
    seo_title = models.CharField(
        max_length=70,
        blank=True,
        help_text="Override browser/SERP title (max ~60–70 chars).",
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="Meta description for search results.",
    )
    focus_keyword = models.CharField(max_length=100, blank=True)
    related_keywords = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated related keywords.",
    )
    og_image = models.ImageField(upload_to="seo/og/", blank=True, null=True)
    canonical_url = models.URLField(blank=True)
    robots_index = models.BooleanField(default=True)
    robots_follow = models.BooleanField(default=True)
    # {"en": "ready", "pt": "draft", "fr": "draft", "es": "draft"}
    locale_status = models.JSONField(
        default=dict,
        blank=True,
        help_text='Locale readiness map, e.g. {"en":"ready","pt":"draft"}',
    )
    # Optional per-locale SEO overrides: {"pt":{"seo_title":"...","meta_description":"..."}}
    locale_seo = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def slug_source(self) -> str:
        for attr in ("title", "name", "seo_title"):
            value = getattr(self, attr, None)
            if value:
                return str(value)
        return "item"

    def ensure_slug(self) -> None:
        if self.slug:
            return
        base = slugify(self.slug_source())[:200] or "item"
        candidate = base
        model = self.__class__
        n = 2
        while model.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
            candidate = f"{base}-{n}"
            n += 1
        self.slug = candidate

    def save(self, *args, **kwargs):
        self.ensure_slug()
        if not self.locale_status:
            self.locale_status = {"en": "ready", "pt": "draft", "fr": "draft", "es": "draft"}
        super().save(*args, **kwargs)

    def is_locale_ready(self, locale: str) -> bool:
        status = (self.locale_status or {}).get(locale, "draft" if locale != "en" else "ready")
        return status == "ready" and self.robots_index

    def seo_completeness(self) -> dict:
        checks = {
            "slug": bool(self.slug),
            "seo_title": bool(self.seo_title),
            "meta_description": bool(self.meta_description),
            "focus_keyword": bool(self.focus_keyword),
            "og_image": bool(self.og_image),
        }
        score = int(100 * sum(1 for v in checks.values() if v) / len(checks))
        return {"score": score, "checks": checks}
