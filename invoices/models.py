from django.db import models
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from decimal import Decimal
import uuid


def today():
    return timezone.now().date()


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    ]

    invoice_number = models.CharField(max_length=50, unique=True)
    client_name = models.CharField(max_length=200)
    client_email = models.EmailField()
    client_address = models.TextField()
    client_phone = models.CharField(max_length=20, blank=True, null=True)

    issue_date = models.DateField(default=today)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    include_vat = models.BooleanField(default=True, help_text='Apply South African VAT (15%)')
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal('15.00'))
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    notes = models.TextField(blank=True, null=True)
    terms_conditions = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.client_name}"

    def recalculate_totals(self):
        items = list(self.items.all()) if self.pk else []
        if items:
            self.subtotal = sum((item.total_price for item in items), Decimal('0.00'))

        if self.include_vat:
            if not self.tax_rate or Decimal(self.tax_rate) == 0:
                self.tax_rate = Decimal('15.00')
            self.tax_amount = (Decimal(self.subtotal) * Decimal(self.tax_rate)) / Decimal('100')
        else:
            self.tax_rate = Decimal('0.00')
            self.tax_amount = Decimal('0.00')

        self.total_amount = Decimal(self.subtotal) + Decimal(self.tax_amount)

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"FC-{timezone.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"

        # Recalc when items are not yet available (create) or after items exist
        if not self.include_vat:
            self.tax_rate = Decimal('0.00')
            self.tax_amount = Decimal('0.00')
            self.total_amount = Decimal(self.subtotal or 0)
        else:
            rate = Decimal(self.tax_rate or 15)
            self.tax_rate = rate
            self.tax_amount = (Decimal(self.subtotal or 0) * rate) / Decimal('100')
            self.total_amount = Decimal(self.subtotal or 0) + self.tax_amount

        super().save(*args, **kwargs)

    def send_invoice_email(self):
        vat_line = (
            f"- VAT ({self.tax_rate}%): R{self.tax_amount}"
            if self.include_vat and Decimal(self.tax_rate) > 0
            else "- VAT: Not applicable"
        )
        subject = f"Invoice {self.invoice_number} - Family Cladding"
        message = f"""Dear {self.client_name},

Please find your invoice details from Family Cladding below.

Invoice Number: {self.invoice_number}
Issue Date: {self.issue_date}
Due Date: {self.due_date}
Subtotal: R{self.subtotal}
{vat_line}
Total Amount: R{self.total_amount}

PAYMENT INFORMATION:
Bank: Nedbank
Name: Family Cladding
Account: 1185169733
Please use the invoice number as your payment reference.

Payment Terms: {self.terms_conditions or 'Payment due within 30 days'}

{f'Notes: {self.notes}' if self.notes else ''}

If you have any questions regarding this invoice, please contact us.

Best regards,
Family Cladding Team
49 Windsor Close, Maitland, Cape Town
info@familycladding.co.za
+27 73 426 0258
"""
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,  # Family Cladding <info@familycladding.co.za>
                [self.client_email],
                fail_silently=False,
            )
            self.status = 'sent'
            self.sent_at = timezone.now()
            self.save()
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, related_name='items', on_delete=models.CASCADE)
    description = models.CharField(max_length=500)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.total_price = Decimal(self.quantity) * Decimal(self.unit_price)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.description} - {self.quantity} x R{self.unit_price}"
