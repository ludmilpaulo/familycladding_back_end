from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly

from .models import RedirectRule
from .serializers import RedirectRuleSerializer


class RedirectRuleListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = RedirectRuleSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = RedirectRule.objects.all()
        if self.request.query_params.get("active") == "1":
            qs = qs.filter(is_active=True)
        return qs


class RedirectRuleRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = RedirectRule.objects.all()
    serializer_class = RedirectRuleSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]


class ActiveRedirectLookupAPIView(generics.ListAPIView):
    """Public compact list for Next.js middleware/edge redirect maps."""

    serializer_class = RedirectRuleSerializer
    permission_classes = [AllowAny]
    authentication_classes = []

    def get_queryset(self):
        return RedirectRule.objects.filter(is_active=True)
