from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.core.cache import cache
from django.utils import timezone
from .models import Invoice
from .serializers import InvoiceSerializer


def clear_invoice_cache():
    cache.delete('invoice_list')


class InvoiceListCreateAPIView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = InvoiceSerializer

    def get_queryset(self):
        return Invoice.objects.prefetch_related('items').all().order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save()
        clear_invoice_cache()


class InvoiceRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    queryset = Invoice.objects.prefetch_related('items')
    serializer_class = InvoiceSerializer

    def perform_update(self, serializer):
        serializer.save()
        clear_invoice_cache()

    def perform_destroy(self, instance):
        instance.delete()
        clear_invoice_cache()


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_invoice(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
        success = invoice.send_invoice_email()
        clear_invoice_cache()

        if success:
            return Response({'message': 'Invoice sent successfully'}, status=status.HTTP_200_OK)
        return Response({'error': 'Failed to send invoice'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Invoice.DoesNotExist:
        return Response({'error': 'Invoice not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_paid(request, pk):
    try:
        invoice = Invoice.objects.get(pk=pk)
        invoice.status = 'paid'
        invoice.paid_at = timezone.now()
        invoice.save()
        clear_invoice_cache()
        return Response({'message': 'Invoice marked as paid'}, status=status.HTTP_200_OK)
    except Invoice.DoesNotExist:
        return Response({'error': 'Invoice not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
