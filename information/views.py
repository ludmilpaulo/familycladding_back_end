from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAuthenticatedOrReadOnly
from django.core.cache import cache
from django.db.models import Prefetch
from .models import Image, Carousel, AboutUs, Why_Choose_Us, Team, Contact
from .serializers import ImageSerializer, CarouselSerializer, AboutUsSerializer, WhyChooseUsSerializer, TeamSerializer, ContactSerializer

# ListCreateAPIView for creating and listing all instances
class ImageListCreateAPIView(generics.ListCreateAPIView):
    queryset = Image.objects.all()
    serializer_class = ImageSerializer

class CarouselListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CarouselSerializer
    
    def get_queryset(self):
        cache_key = 'carousel_list'
        queryset = cache.get(cache_key)
        if queryset is None:
            queryset = Carousel.objects.prefetch_related('image').all()
            cache.set(cache_key, queryset, 300)  # Cache for 5 minutes
        return queryset

class AboutUsListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = AboutUsSerializer
    
    def get_queryset(self):
        cache_key = 'aboutus_list'
        queryset = cache.get(cache_key)
        if queryset is None:
            queryset = AboutUs.objects.all()
            cache.set(cache_key, queryset, 600)  # Cache for 10 minutes
        return queryset

class WhyChooseUsListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = WhyChooseUsSerializer
    
    def get_queryset(self):
        cache_key = 'whychooseus_list'
        queryset = cache.get(cache_key)
        if queryset is None:
            queryset = Why_Choose_Us.objects.all()
            cache.set(cache_key, queryset, 600)  # Cache for 10 minutes
        return queryset

class TeamListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TeamSerializer
    
    def get_queryset(self):
        cache_key = 'team_list'
        queryset = cache.get(cache_key)
        if queryset is None:
            queryset = Team.objects.all()
            cache.set(cache_key, queryset, 600)  # Cache for 10 minutes
        return queryset

class ContactListCreateAPIView(generics.ListCreateAPIView):
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer

    def get_permissions(self):
        # Public can submit enquiries; only staff can list them.
        if self.request.method == 'POST':
            return [AllowAny()]
        return [IsAuthenticated()]

# RetrieveUpdateDestroyAPIView for retrieving, updating and deleting a single instance
class ImageRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Image.objects.all()
    serializer_class = ImageSerializer

class CarouselRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Carousel.objects.all()
    serializer_class = CarouselSerializer

class AboutUsRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AboutUs.objects.all()
    serializer_class = AboutUsSerializer

class WhyChooseUsRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Why_Choose_Us.objects.all()
    serializer_class = WhyChooseUsSerializer

class TeamRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Team.objects.all()
    serializer_class = TeamSerializer

class ContactRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer

from .models import Testimonial
from .serializers import TestimonialSerializer
from django.conf import settings
from django.core.mail import send_mail


class TestimonialListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = TestimonialSerializer

    def get_permissions(self):
        # Public can submit reviews; listing published reviews is open; admin lists all.
        if self.request.method == "POST":
            return [AllowAny()]
        return [AllowAny()]

    def get_queryset(self):
        qs = Testimonial.objects.all().order_by("-id")
        user = self.request.user
        if user and user.is_authenticated:
            return qs
        return qs.filter(is_approved=True)

    def perform_create(self, serializer):
        user = self.request.user
        if user and user.is_authenticated:
            approved = bool(serializer.validated_data.get("is_approved", True))
        else:
            approved = False
        testimonial = serializer.save(is_approved=approved)
        if not approved:
            try:
                send_mail(
                    subject=f"New client review from {testimonial.author}",
                    message=(
                        f"A new review was submitted and needs approval.\n\n"
                        f"Author: {testimonial.author}\n"
                        f"Company: {testimonial.company}\n"
                        f"Rating: {testimonial.stars}/5\n\n"
                        f"{testimonial.content}\n\n"
                        f"Approve it in Admin → Testimonials."
                    ),
                    from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "info@familycladding.co.za"),
                    recipient_list=[getattr(settings, "DEFAULT_FROM_EMAIL", "info@familycladding.co.za")],
                    fail_silently=True,
                )
            except Exception:
                pass


class TestimonialRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Testimonial.objects.all()
    serializer_class = TestimonialSerializer
    permission_classes = [IsAuthenticated]
 