from django.contrib import admin

from .models import RedirectRule


@admin.register(RedirectRule)
class RedirectRuleAdmin(admin.ModelAdmin):
    list_display = ("from_path", "to_path", "status_code", "is_active", "updated_at")
    list_filter = ("is_active", "status_code")
    search_fields = ("from_path", "to_path", "note")
