from django.urls import path

from .views import (
    ServiceBySlugRetrieveAPIView,
    ServiceListCreateAPIView,
    ServiceRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("services/", ServiceListCreateAPIView.as_view(), name="service-list-create"),
    path("services/slug/<slug:slug>/", ServiceBySlugRetrieveAPIView.as_view(), name="service-by-slug"),
    path("services/<int:pk>/", ServiceRetrieveUpdateDestroyAPIView.as_view(), name="service-detail"),
]
