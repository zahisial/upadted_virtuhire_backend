from rest_framework import serializers
from .models import Invoice, Payment


class InvoiceSerializer(serializers.ModelSerializer):
    client_name = serializers.SerializerMethodField()

    class Meta:
        model = Invoice
        fields = ['id', 'client', 'client_name', 'invoice_number', 'amount', 'vat_amount',
                  'status', 'description', 'pdf_url', 'due_date', 'paid_at', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_client_name(self, obj):
        return str(obj.client)


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'client', 'invoice', 'amount', 'payment_type', 'status',
                  'stripe_payment_intent_id', 'created_at']
        read_only_fields = ['id', 'created_at']
