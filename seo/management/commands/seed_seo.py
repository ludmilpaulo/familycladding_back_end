from django.core.management.base import BaseCommand
from django.utils.text import slugify

from projects.models import Project
from seo.models import SitePageSEO, SiteSEOSettings
from services.models import Service


DEFAULT_PAGES = [
    ("home", "/", "Premium Stone Cladding & Construction Worldwide", "Family Cladding delivers premium stone cladding, gabions, tiling and façade craftsmanship worldwide."),
    ("about", "/about", "About Family Cladding | Stone Craftsmanship", "Meet the Cape Town cladding specialists behind premium natural stone façades."),
    ("services", "/services", "Cladding Services | Stone, Timber, Brick & Slate", "Explore natural stone, dry pack, timber, brick, slate and specialist façade installation."),
    ("projects", "/projects", "Project Gallery | Completed Stone Façades", "Browse completed Family Cladding projects and façade craftsmanship."),
    ("contact", "/contact", "Contact & Quote Request | Family Cladding", "Request a cladding quote. Share drawings, site photos and material preferences."),
    ("faq", "/faq", "FAQ | Cladding Quotes, Timelines & Materials", "Answers about services, quotations, timelines and materials."),
    ("blog", "/blog", "Insights | Stone Cladding & Façade Guides", "Practical guides on stone cladding, façade materials and project planning."),
    ("privacy", "/privacy", "Privacy Policy", "How Family Cladding collects, uses and protects personal information."),
    ("terms", "/terms", "Terms of Service", "Terms governing use of the Family Cladding website and related services."),
]


class Command(BaseCommand):
    help = "Seed Site SEO settings, English page SEO rows, and entity SEO defaults"

    def handle(self, *args, **options):
        settings = SiteSEOSettings.get_solo()
        self.stdout.write(self.style.SUCCESS(f"Site SEO settings ready (id={settings.id})"))

        for page_key, path, title, description in DEFAULT_PAGES:
            obj, created = SitePageSEO.objects.update_or_create(
                page_key=page_key,
                locale="en",
                defaults={
                    "path": path,
                    "seo_title": title,
                    "meta_description": description,
                    "locale_ready": True,
                    "robots_index": True,
                    "robots_follow": True,
                },
            )
            # Draft locale shells — not ready for sitemap
            for locale in ("pt", "fr", "es"):
                SitePageSEO.objects.get_or_create(
                    page_key=page_key,
                    locale=locale,
                    defaults={
                        "path": path,
                        "seo_title": title,
                        "meta_description": description,
                        "locale_ready": False,
                        "robots_index": False,
                        "robots_follow": True,
                    },
                )
            self.stdout.write(f"{'Created' if created else 'Updated'} page SEO: {page_key}")

        for service in Service.objects.all():
            changed = False
            if not service.slug:
                service.slug = slugify(service.title) or f"service-{service.id}"
                changed = True
            if not service.seo_title:
                service.seo_title = f"{service.title} Cladding | Family Cladding"[:70]
                changed = True
            if not service.meta_description:
                service.meta_description = (
                    f"Professional {service.title} cladding from Family Cladding in Cape Town "
                    f"for residential and commercial projects."
                )[:160]
                changed = True
            if not service.locale_status:
                service.locale_status = {"en": "ready", "pt": "draft", "fr": "draft", "es": "draft"}
                changed = True
            if changed:
                service.save()
                self.stdout.write(f"Updated service SEO: {service.slug}")

        for project in Project.objects.all():
            changed = False
            if not project.slug:
                project.slug = slugify(project.name) or f"project-{project.id}"
                changed = True
            if not project.seo_title:
                project.seo_title = f"{project.name} | Family Cladding Project"[:70]
                changed = True
            if not project.meta_description:
                project.meta_description = (project.description or project.name)[:160]
                changed = True
            if not project.locale_status:
                project.locale_status = {"en": "ready", "pt": "draft", "fr": "draft", "es": "draft"}
                changed = True
            if changed:
                project.save()
                self.stdout.write(f"Updated project SEO: {project.slug}")

        self.stdout.write(self.style.SUCCESS("SEO seed complete"))
