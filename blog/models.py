from django.db import models
from django_ckeditor_5.fields import CKEditor5Field

from core.seo import SEOFieldsMixin


class BlogPost(SEOFieldsMixin):
    STATUS_DRAFT = "draft"
    STATUS_PUBLISHED = "published"
    STATUS_CHOICES = (
        (STATUS_DRAFT, "Draft"),
        (STATUS_PUBLISHED, "Published"),
    )

    title = models.CharField(max_length=200)
    excerpt = models.TextField(blank=True)
    body = CKEditor5Field("Body", config_name="extends")
    featured_image = models.ImageField(upload_to="blog/", blank=True, null=True)
    featured_image_alt = models.CharField(max_length=200, blank=True)
    author_name = models.CharField(max_length=120, default="Family Cladding")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    published_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return self.title
