from django.contrib import admin
from .models import StudioDocument


@admin.register(StudioDocument)
class StudioDocumentAdmin(admin.ModelAdmin):
    list_display = ('title', 'doc_type', 'status', 'recipient_email', 'updated_at')
    list_filter = ('status', 'doc_type')
    search_fields = ('title', 'recipient_name', 'recipient_email')
