from django.db import models


class RedirectRule(models.Model):
    from_path = models.CharField(
        max_length=500,
        unique=True,
        help_text="Incoming path including query string if needed, e.g. /serviceDetails?id=1",
    )
    to_path = models.CharField(
        max_length=500,
        help_text="Destination path or absolute URL, e.g. /en/services/stone-cladding",
    )
    status_code = models.PositiveSmallIntegerField(
        default=301,
        choices=((301, "301 Permanent"), (302, "302 Temporary")),
    )
    is_active = models.BooleanField(default=True)
    note = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["from_path"]

    def __str__(self):
        return f"{self.from_path} → {self.to_path} ({self.status_code})"
