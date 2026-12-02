from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from blog.models import BlogPost
from projects.models import Project
from services.models import Service

from .models import SitePageSEO, SiteSEOSettings
from .serializers import SitePageSEOSerializer, SiteSEOSettingsSerializer


class SiteSEOSettingsAPIView(APIView):
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get(self, request):
        settings = SiteSEOSettings.get_solo()
        return Response(SiteSEOSettingsSerializer(settings).data)

    def put(self, request):
        if not request.user.is_authenticated:
            return Response({"detail": "Authentication required."}, status=status.HTTP_401_UNAUTHORIZED)
        settings = SiteSEOSettings.get_solo()
        serializer = SiteSEOSettingsSerializer(settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request):
        return self.put(request)


class SitePageSEOListCreateAPIView(generics.ListCreateAPIView):
    queryset = SitePageSEO.objects.all()
    serializer_class = SitePageSEOSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        locale = self.request.query_params.get("locale")
        page_key = self.request.query_params.get("page_key")
        if locale:
            qs = qs.filter(locale=locale)
        if page_key:
            qs = qs.filter(page_key=page_key)
        return qs


class SitePageSEORetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SitePageSEO.objects.all()
    serializer_class = SitePageSEOSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class SEOCompletenessReportAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        services = list(Service.objects.all())
        projects = list(Project.objects.all())
        posts = list(BlogPost.objects.all())
        pages = list(SitePageSEO.objects.all())

        def summarize(items, label_attr):
            rows = []
            missing_title = 0
            missing_desc = 0
            missing_slug = 0
            for item in items:
                completeness = item.seo_completeness() if hasattr(item, "seo_completeness") else None
                seo_title = getattr(item, "seo_title", "") or ""
                meta_description = getattr(item, "meta_description", "") or ""
                slug = getattr(item, "slug", "") or ""
                if not seo_title:
                    missing_title += 1
                if not meta_description:
                    missing_desc += 1
                if not slug:
                    missing_slug += 1
                rows.append(
                    {
                        "id": item.id,
                        "label": getattr(item, label_attr, str(item)),
                        "slug": slug,
                        "seo_title": seo_title,
                        "meta_description": meta_description,
                        "completeness": completeness,
                        "robots_index": getattr(item, "robots_index", True),
                    }
                )
            return {
                "count": len(items),
                "missing_seo_title": missing_title,
                "missing_meta_description": missing_desc,
                "missing_slug": missing_slug,
                "items": rows,
            }

        titles = [r["seo_title"] for r in summarize(services, "title")["items"] if r["seo_title"]]
        titles += [r["seo_title"] for r in summarize(projects, "name")["items"] if r["seo_title"]]
        titles += [r["seo_title"] for r in summarize(posts, "title")["items"] if r["seo_title"]]
        titles += [p.seo_title for p in pages if p.seo_title]
        duplicates = sorted({t for t in titles if titles.count(t) > 1})

        return Response(
            {
                "services": summarize(services, "title"),
                "projects": summarize(projects, "name"),
                "blog_posts": summarize(posts, "title"),
                "site_pages": {
                    "count": len(pages),
                    "missing_seo_title": sum(1 for p in pages if not p.seo_title),
                    "missing_meta_description": sum(1 for p in pages if not p.meta_description),
                    "items": [
                        {
                            "id": p.id,
                            "page_key": p.page_key,
                            "locale": p.locale,
                            "seo_title": p.seo_title,
                            "meta_description": p.meta_description,
                            "locale_ready": p.locale_ready,
                            "robots_index": p.robots_index,
                        }
                        for p in pages
                    ],
                },
                "duplicate_seo_titles": duplicates,
                "settings": SiteSEOSettingsSerializer(SiteSEOSettings.get_solo()).data,
            }
        )


class PublicSitemapDataAPIView(APIView):
    """Public payload consumed by Next.js sitemap.ts"""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        settings = SiteSEOSettings.get_solo()
        locales = ["en", "pt", "fr", "es"]

        def entity_entries(qs, path_prefix, label_attr="title"):
            out = []
            for obj in qs:
                for locale in locales:
                    if not obj.is_locale_ready(locale):
                        continue
                    out.append(
                        {
                            "locale": locale,
                            "slug": obj.slug,
                            "path": f"/{locale}{path_prefix}/{obj.slug}",
                            "lastModified": (obj.updated_at.isoformat() if getattr(obj, "updated_at", None) else None),
                            "label": getattr(obj, label_attr, obj.slug),
                        }
                    )
            return out

        services = (
            entity_entries(Service.objects.filter(robots_index=True), "/services", "title")
            if settings.include_services_in_sitemap
            else []
        )
        projects = (
            entity_entries(Project.objects.filter(robots_index=True), "/projects", "name")
            if settings.include_projects_in_sitemap
            else []
        )
        posts = []
        if settings.include_blog_in_sitemap:
            posts = entity_entries(
                BlogPost.objects.filter(status=BlogPost.STATUS_PUBLISHED, robots_index=True),
                "/blog",
                "title",
            )

        pages = []
        for page in SitePageSEO.objects.filter(robots_index=True, locale_ready=True):
            pages.append(
                {
                    "locale": page.locale,
                    "page_key": page.page_key,
                    "path": f"/{page.locale}{page.path}",
                    "lastModified": page.updated_at.isoformat() if page.updated_at else None,
                }
            )

        return Response(
            {
                "indexing_enabled": settings.indexing_enabled,
                "services": services,
                "projects": projects,
                "blog_posts": posts,
                "pages": pages,
            }
        )
