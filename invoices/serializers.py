from rest_framework import serializers
from decimal import Decimal
from .models import Invoice, InvoiceItem


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = ['id', 'description', 'quantity', 'unit_price', 'total_price']
        read_only_fields = ['total_price']


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, required=False)

    class Meta:
        model = Invoice
        fields = '__all__'
        read_only_fields = [
            'invoice_number',
            'tax_amount',
            'total_amount',
            'created_at',
            'updated_at',
            'sent_at',
            'paid_at',
        ]

    def _sync_items(self, invoice, items_data):
        invoice.items.all().delete()
        for item_data in items_data:
            item_data.pop('id', None)
            item_data.pop('total_price', None)
            InvoiceItem.objects.create(invoice=invoice, **item_data)

        items = list(invoice.items.all())
        invoice.subtotal = sum((item.total_price for item in items), Decimal('0.00'))
        invoice.save()

    def create(self, validated_data):
        items_data = validated_data.pop('items', [])
        include_vat = validated_data.get('include_vat', True)
        if not include_vat:
            validated_data['tax_rate'] = Decimal('0.00')
        elif not validated_data.get('tax_rate'):
            validated_data['tax_rate'] = Decimal('15.00')

        if items_data:
            subtotal = sum(
                (Decimal(item.get('quantity', 0)) * Decimal(item.get('unit_price', 0)))
                for item in items_data
            )
            validated_data['subtotal'] = subtotal

        invoice = Invoice.objects.create(**validated_data)
        if items_data:
            self._sync_items(invoice, items_data)
        return invoice

    def update(self, instance, validated_data):
        items_data = validated_data.pop('items', None)

        include_vat = validated_data.get('include_vat', instance.include_vat)
        if not include_vat:
            validated_data['tax_rate'] = Decimal('0.00')
        elif 'tax_rate' not in validated_data:
            validated_data['tax_rate'] = instance.tax_rate or Decimal('15.00')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if items_data is not None:
            self._sync_items(instance, items_data)

        return instance
