from rest_framework import serializers
from .models import StudioDocument


class StudioDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudioDocument
        fields = [
            'id',
            'title',
            'doc_type',
            'body_html',
            'status',
            'recipient_name',
            'recipient_email',
            'signer_name',
            'signature_data',
            'signed_at',
            'sent_at',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['signed_at', 'sent_at', 'created_at', 'updated_at']
