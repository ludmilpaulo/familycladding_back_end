# Generated manually to avoid unique blank slug collisions on existing rows

from django.db import migrations, models
from django.utils.text import slugify


def backfill_service_slugs_and_redirects(apps, schema_editor):
    Service = apps.get_model("services", "Service")
    RedirectRule = apps.get_model("redirects", "RedirectRule")
    used = set()
    for service in Service.objects.all().order_by("id"):
        base = slugify(service.title)[:200] or f"service-{service.id}"
        candidate = base
        n = 2
        while candidate in used:
            candidate = f"{base}-{n}"
            n += 1
        used.add(candidate)
        service.slug = candidate
        if not service.locale_status:
            service.locale_status = {"en": "ready", "pt": "draft", "fr": "draft", "es": "draft"}
        service.save(update_fields=["slug", "locale_status"])
        RedirectRule.objects.get_or_create(
            from_path=f"/serviceDetails?id={service.id}",
            defaults={
                "to_path": f"/en/services/{candidate}",
                "status_code": 301,
                "is_active": True,
                "note": "Legacy query-string service detail URL",
            },
        )
    RedirectRule.objects.get_or_create(
        from_path="/testimonial",
        defaults={
            "to_path": "/en/review",
            "status_code": 301,
            "is_active": True,
            "note": "Legacy testimonial alias",
        },
    )
    RedirectRule.objects.get_or_create(
        from_path="/serviceDetails",
        defaults={
            "to_path": "/en/services",
            "status_code": 301,
            "is_active": True,
            "note": "Bare legacy service details path",
        },
    )


class Migration(migrations.Migration):

    dependencies = [
        ("services", "0001_initial"),
        ("redirects", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="service",
            name="canonical_url",
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name="service",
            name="focus_keyword",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name="service",
            name="locale_seo",
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AddField(
            model_name="service",
            name="locale_status",
            field=models.JSONField(
                blank=True,
                default=dict,
                help_text='Locale readiness map, e.g. {"en":"ready","pt":"draft"}',
            ),
        ),
        migrations.AddField(
            model_name="service",
            name="meta_description",
            field=models.CharField(
                blank=True,
                help_text="Meta description for search results.",
                max_length=160,
            ),
        ),
        migrations.AddField(
            model_name="service",
            name="og_image",
            field=models.ImageField(blank=True, null=True, upload_to="seo/og/"),
        ),
        migrations.AddField(
            model_name="service",
            name="related_keywords",
            field=models.CharField(
                blank=True,
                help_text="Comma-separated related keywords.",
                max_length=255,
            ),
        ),
        migrations.AddField(
            model_name="service",
            name="robots_follow",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="service",
            name="robots_index",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="service",
            name="seo_title",
            field=models.CharField(
                blank=True,
                help_text="Override browser/SERP title (max ~60–70 chars).",
                max_length=70,
            ),
        ),
        migrations.AddField(
            model_name="service",
            name="slug",
            field=models.SlugField(blank=True, max_length=220, null=True),
        ),
        migrations.AddField(
            model_name="service",
            name="updated_at",
            field=models.DateTimeField(auto_now=True),
        ),
        migrations.RunPython(backfill_service_slugs_and_redirects, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="service",
            name="slug",
            field=models.SlugField(blank=True, max_length=220, null=True, unique=True),
        ),
    ]
