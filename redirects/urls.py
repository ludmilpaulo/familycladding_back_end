from django.urls import path

from .views import (
    ActiveRedirectLookupAPIView,
    RedirectRuleListCreateAPIView,
    RedirectRuleRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("rules/", RedirectRuleListCreateAPIView.as_view(), name="redirect-list-create"),
    path("rules/<int:pk>/", RedirectRuleRetrieveUpdateDestroyAPIView.as_view(), name="redirect-detail"),
    path("active/", ActiveRedirectLookupAPIView.as_view(), name="redirect-active"),
]
