from django.contrib import admin
from .models import Invoice, Payment

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'client', 'amount', 'status', 'due_date', 'created_at']
    list_filter = ['status']
    search_fields = ['invoice_number', 'client__user__email']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['client', 'amount', 'payment_type', 'status', 'created_at']
    list_filter = ['payment_type', 'status']
