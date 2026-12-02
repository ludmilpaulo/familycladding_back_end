from rest_framework import generics
from django.core.cache import cache

from .models import Project
from .serializers import ProjectSerializer

PROJECT_LIST_CACHE_KEY = "project_list_payload"


class ProjectListCreate(generics.ListCreateAPIView):
    serializer_class = ProjectSerializer
    queryset = Project.objects.prefetch_related("pictures").all()

    def list(self, request, *args, **kwargs):
        cached = cache.get(PROJECT_LIST_CACHE_KEY)
        if cached is not None and not request.query_params:
            from rest_framework.response import Response

            return Response(cached)

        response = super().list(request, *args, **kwargs)
        if response.data and not request.query_params:
            cache.set(PROJECT_LIST_CACHE_KEY, response.data, 300)
        return response

    def perform_create(self, serializer):
        super().perform_create(serializer)
        cache.delete(PROJECT_LIST_CACHE_KEY)


class ProjectRetrieveUpdateDestroy(generics.RetrieveUpdateDestroyAPIView):
    queryset = Project.objects.prefetch_related("pictures").all()
    serializer_class = ProjectSerializer

    def perform_update(self, serializer):
        super().perform_update(serializer)
        cache.delete(PROJECT_LIST_CACHE_KEY)

    def perform_destroy(self, instance):
        super().perform_destroy(instance)
        cache.delete(PROJECT_LIST_CACHE_KEY)


class ProjectBySlugRetrieveAPIView(generics.RetrieveAPIView):
    queryset = Project.objects.prefetch_related("pictures").all()
    serializer_class = ProjectSerializer
    lookup_field = "slug"
