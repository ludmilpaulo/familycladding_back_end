from django.utils import timezone
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly

from .models import BlogPost
from .serializers import BlogPostSerializer


class BlogPostListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = BlogPostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = BlogPost.objects.all()
        if not self.request.user.is_authenticated:
            qs = qs.filter(status=BlogPost.STATUS_PUBLISHED, robots_index=True)
        slug = self.request.query_params.get("slug")
        if slug:
            qs = qs.filter(slug=slug)
        locale = self.request.query_params.get("locale")
        if locale and not self.request.user.is_authenticated:
            # Public: only ready locales (en always if published & robots_index)
            ready_ids = [
                p.id
                for p in qs
                if p.is_locale_ready(locale)
            ]
            qs = qs.filter(id__in=ready_ids)
        return qs

    def perform_create(self, serializer):
        status = serializer.validated_data.get("status", BlogPost.STATUS_DRAFT)
        extras = {}
        if status == BlogPost.STATUS_PUBLISHED and not serializer.validated_data.get("published_at"):
            extras["published_at"] = timezone.now()
        serializer.save(**extras)


class BlogPostRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = BlogPostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    lookup_field = "slug"
    lookup_url_kwarg = "slug"

    def get_queryset(self):
        qs = BlogPost.objects.all()
        if not self.request.user.is_authenticated:
            qs = qs.filter(status=BlogPost.STATUS_PUBLISHED, robots_index=True)
        return qs

    def perform_update(self, serializer):
        status = serializer.validated_data.get("status", serializer.instance.status)
        extras = {}
        if status == BlogPost.STATUS_PUBLISHED and not serializer.instance.published_at:
            extras["published_at"] = timezone.now()
        serializer.save(**extras)


class BlogPostByIdRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """Admin CRUD by primary key."""

    queryset = BlogPost.objects.all()
    serializer_class = BlogPostSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
