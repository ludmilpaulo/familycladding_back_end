from rest_framework import generics
from django.core.cache import cache

from .models import Service
from .serializers import ServiceSerializer

SERVICE_LIST_CACHE_KEY = "service_list_payload"


class ServiceListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ServiceSerializer
    queryset = Service.objects.all()

    def list(self, request, *args, **kwargs):
        cached = cache.get(SERVICE_LIST_CACHE_KEY)
        if cached is not None and not request.query_params:
            from rest_framework.response import Response

            return Response(cached)

        response = super().list(request, *args, **kwargs)
        if response.data and not request.query_params:
            cache.set(SERVICE_LIST_CACHE_KEY, response.data, 600)
        return response

    def perform_create(self, serializer):
        super().perform_create(serializer)
        cache.delete(SERVICE_LIST_CACHE_KEY)


class ServiceRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer

    def perform_update(self, serializer):
        super().perform_update(serializer)
        cache.delete(SERVICE_LIST_CACHE_KEY)

    def perform_destroy(self, instance):
        super().perform_destroy(instance)
        cache.delete(SERVICE_LIST_CACHE_KEY)


class ServiceBySlugRetrieveAPIView(generics.RetrieveAPIView):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    lookup_field = "slug"
