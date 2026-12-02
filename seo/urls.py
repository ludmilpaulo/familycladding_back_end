from django.urls import path

from .views import (
    PublicSitemapDataAPIView,
    SEOCompletenessReportAPIView,
    SitePageSEOListCreateAPIView,
    SitePageSEORetrieveUpdateDestroyAPIView,
    SiteSEOSettingsAPIView,
)

urlpatterns = [
    path("settings/", SiteSEOSettingsAPIView.as_view(), name="seo-settings"),
    path("pages/", SitePageSEOListCreateAPIView.as_view(), name="seo-pages"),
    path("pages/<int:pk>/", SitePageSEORetrieveUpdateDestroyAPIView.as_view(), name="seo-page-detail"),
    path("report/", SEOCompletenessReportAPIView.as_view(), name="seo-report"),
    path("sitemap-data/", PublicSitemapDataAPIView.as_view(), name="seo-sitemap-data"),
]
