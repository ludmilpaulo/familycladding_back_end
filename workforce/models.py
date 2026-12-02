from decimal import Decimal
from django.db import models
from django.db.models import Sum


class Employee(models.Model):
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=120, blank=True, default='')
    phone = models.CharField(max_length=40, blank=True, default='')
    email = models.EmailField(blank=True, default='')
    default_daily_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Optional default daily pay amount',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class AttendanceEntry(models.Model):
    employee = models.ForeignKey(
        Employee,
        related_name='attendance_entries',
        on_delete=models.CASCADE,
    )
    date = models.DateField()
    present = models.BooleanField(default=True)
    daily_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Optional pay for this day; falls back to employee default',
    )
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', 'employee__name']
        unique_together = [('employee', 'date')]

    def __str__(self):
        return f'{self.employee.name} — {self.date}'

    @property
    def weekday(self):
        return self.date.strftime('%A')

    @property
    def weekday_number(self):
        # Monday=1 … Sunday=7
        return self.date.isoweekday()

    @property
    def month(self):
        return self.date.month

    @property
    def month_name(self):
        return self.date.strftime('%B')

    @property
    def year(self):
        return self.date.year

    @property
    def week_of_year(self):
        return int(self.date.strftime('%V'))

    @property
    def day(self):
        return self.date.day

    @property
    def effective_amount(self):
        if not self.present:
            return Decimal('0.00')
        if self.daily_amount is not None:
            return Decimal(self.daily_amount)
        if self.employee.default_daily_amount is not None:
            return Decimal(self.employee.default_daily_amount)
        return Decimal('0.00')

    @classmethod
    def total_for_queryset(cls, qs):
        total = Decimal('0.00')
        for entry in qs.select_related('employee'):
            total += entry.effective_amount
        return total
