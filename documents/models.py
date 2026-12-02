from django.conf import settings
from django.core.mail import send_mail
from django.db import models
from django.utils import timezone


class StudioDocument(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('final', 'Final'),
        ('signed', 'Signed'),
        ('sent', 'Sent'),
    ]
    TYPE_CHOICES = [
        ('letter', 'Letter'),
        ('quote', 'Quotation letter'),
        ('contract', 'Agreement'),
        ('notice', 'Notice'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=255)
    doc_type = models.CharField(max_length=40, choices=TYPE_CHOICES, default='letter')
    body_html = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    recipient_name = models.CharField(max_length=200, blank=True, default='')
    recipient_email = models.EmailField(blank=True, default='')
    signer_name = models.CharField(max_length=200, blank=True, default='')
    signature_data = models.TextField(blank=True, default='', help_text='Base64 signature image')
    signed_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return self.title

    def mark_signed(self, signer_name: str, signature_data: str):
        self.signer_name = signer_name
        self.signature_data = signature_data
        self.signed_at = timezone.now()
        self.status = 'signed'
        self.save()

    def send_email(self):
        if not self.recipient_email:
            return False

        plain = (
            f'Dear {self.recipient_name or "Client"},\n\n'
            f'Please find the Family Cladding document: {self.title}.\n\n'
            f'Status: {self.status}\n'
            f'{"Signed by: " + self.signer_name if self.signer_name else ""}\n\n'
            f'Best regards,\nFamily Cladding\n'
            f'info@familycladding.co.za\n+27 73 426 0258\n'
        )
        try:
            send_mail(
                subject=f'{self.title} — Family Cladding',
                message=plain,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[self.recipient_email],
                fail_silently=False,
                html_message=None,
            )
            self.status = 'sent' if self.status != 'signed' else self.status
            self.sent_at = timezone.now()
            self.save(update_fields=['status', 'sent_at', 'updated_at'])
            return True
        except Exception as exc:
            print(f'Error sending document email: {exc}')
            return False
