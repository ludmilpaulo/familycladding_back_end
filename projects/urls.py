from django.urls import path

from .views import ProjectBySlugRetrieveAPIView, ProjectListCreate, ProjectRetrieveUpdateDestroy

urlpatterns = [
    path("projects/", ProjectListCreate.as_view(), name="project-list"),
    path("projects/slug/<slug:slug>/", ProjectBySlugRetrieveAPIView.as_view(), name="project-by-slug"),
    path("projects/<int:pk>/", ProjectRetrieveUpdateDestroy.as_view(), name="project-detail"),
]
