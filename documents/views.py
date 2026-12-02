from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import StudioDocument
from .serializers import StudioDocumentSerializer


class DocumentListCreate(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = StudioDocumentSerializer
    queryset = StudioDocument.objects.all()


class DocumentDetail(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = StudioDocumentSerializer
    queryset = StudioDocument.objects.all()


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sign_document(request, pk):
    try:
        doc = StudioDocument.objects.get(pk=pk)
    except StudioDocument.DoesNotExist:
        return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

    signer_name = (request.data.get('signer_name') or '').strip()
    signature_data = (request.data.get('signature_data') or '').strip()
    if not signer_name or not signature_data:
        return Response(
            {'error': 'signer_name and signature_data are required'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    doc.mark_signed(signer_name, signature_data)
    return Response(StudioDocumentSerializer(doc).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_document(request, pk):
    try:
        doc = StudioDocument.objects.get(pk=pk)
    except StudioDocument.DoesNotExist:
        return Response({'error': 'Document not found'}, status=status.HTTP_404_NOT_FOUND)

    recipient_email = (request.data.get('recipient_email') or doc.recipient_email or '').strip()
    recipient_name = (request.data.get('recipient_name') or doc.recipient_name or '').strip()
    if recipient_email:
        doc.recipient_email = recipient_email
    if recipient_name:
        doc.recipient_name = recipient_name
    doc.save(update_fields=['recipient_email', 'recipient_name', 'updated_at'])

    ok = doc.send_email()
    if not ok:
        return Response(
            {'error': 'Failed to send email. Check recipient and SMTP settings.'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
    return Response(StudioDocumentSerializer(doc).data)
