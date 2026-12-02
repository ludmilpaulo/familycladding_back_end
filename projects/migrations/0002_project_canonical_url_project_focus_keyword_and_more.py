# Generated manually to avoid unique blank slug collisions on existing rows

from django.db import migrations, models
from django.utils.text import slugify


def backfill_project_slugs(apps, schema_editor):
    Project = apps.get_model("projects", "Project")
    used = set()
    for project in Project.objects.all().order_by("id"):
        base = slugify(project.name)[:200] or f"project-{project.id}"
        candidate = base
        n = 2
        while candidate in used:
            candidate = f"{base}-{n}"
            n += 1
        used.add(candidate)
        project.slug = candidate
        if not project.locale_status:
            project.locale_status = {"en": "ready", "pt": "draft", "fr": "draft", "es": "draft"}
        project.save(update_fields=["slug", "locale_status"])


class Migration(migrations.Migration):

    dependencies = [
        ("projects", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="project",
            name="canonical_url",
            field=models.URLField(blank=True),
        ),
        migrations.AddField(
            model_name="project",
            name="focus_keyword",
            field=models.CharField(blank=True, max_length=100),
        ),
        migrations.AddField(
            model_name="project",
            name="locale_seo",
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AddField(
            model_name="project",
            name="locale_status",
            field=models.JSONField(
                blank=True,
                default=dict,
                help_text='Locale readiness map, e.g. {"en":"ready","pt":"draft"}',
            ),
        ),
        migrations.AddField(
            model_name="project",
            name="meta_description",
            field=models.CharField(
                blank=True,
                help_text="Meta description for search results.",
                max_length=160,
            ),
        ),
        migrations.AddField(
            model_name="project",
            name="og_image",
            field=models.ImageField(blank=True, null=True, upload_to="seo/og/"),
        ),
        migrations.AddField(
            model_name="project",
            name="related_keywords",
            field=models.CharField(
                blank=True,
                help_text="Comma-separated related keywords.",
                max_length=255,
            ),
        ),
        migrations.AddField(
            model_name="project",
            name="robots_follow",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="project",
            name="robots_index",
            field=models.BooleanField(default=True),
        ),
        migrations.AddField(
            model_name="project",
            name="seo_title",
            field=models.CharField(
                blank=True,
                help_text="Override browser/SERP title (max ~60–70 chars).",
                max_length=70,
            ),
        ),
        migrations.AddField(
            model_name="project",
            name="slug",
            field=models.SlugField(blank=True, max_length=220, null=True),
        ),
        migrations.AddField(
            model_name="project",
            name="updated_at",
            field=models.DateTimeField(auto_now=True),
        ),
        migrations.RunPython(backfill_project_slugs, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="project",
            name="slug",
            field=models.SlugField(blank=True, max_length=220, null=True, unique=True),
        ),
    ]
