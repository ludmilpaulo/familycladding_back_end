from django.urls import path

from .views import (
    BlogPostByIdRetrieveUpdateDestroyAPIView,
    BlogPostListCreateAPIView,
    BlogPostRetrieveUpdateDestroyAPIView,
)

urlpatterns = [
    path("posts/", BlogPostListCreateAPIView.as_view(), name="blog-list-create"),
    path("posts/id/<int:pk>/", BlogPostByIdRetrieveUpdateDestroyAPIView.as_view(), name="blog-by-id"),
    path("posts/<slug:slug>/", BlogPostRetrieveUpdateDestroyAPIView.as_view(), name="blog-detail"),
]
