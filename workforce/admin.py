from django.contrib import admin
from .models import Employee, AttendanceEntry


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'default_daily_amount', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'role', 'email')


@admin.register(AttendanceEntry)
class AttendanceEntryAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'present', 'daily_amount')
    list_filter = ('present', 'date')
    search_fields = ('employee__name',)
