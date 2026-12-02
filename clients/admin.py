from django.contrib import admin

from .models import Appointment, ClientInquiry, ClientProfile, ClientProject


@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "phone", "company", "google_sub", "created_at"]
    search_fields = ["user__email", "user__username", "phone", "company"]


@admin.register(ClientProject)
class ClientProjectAdmin(admin.ModelAdmin):
    list_display = ["title", "client", "status", "progress_percent", "updated_at"]
    list_filter = ["status"]
    search_fields = ["title", "client__email", "location"]


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ["client", "preferred_date", "preferred_time", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["client__email", "service_interest"]


@admin.register(ClientInquiry)
class ClientInquiryAdmin(admin.ModelAdmin):
    list_display = ["subject", "client", "status", "created_at"]
    list_filter = ["status"]
    search_fields = ["subject", "client__email", "message"]
