from django.contrib import admin
from .models import Contract

@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ['client', 'version', 'language', 'status', 'signed_at']
    list_filter = ['status', 'language']
