from rest_framework import serializers
from .models import Contract


class ContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contract
        fields = ['id', 'version', 'language', 'status', 'signed_at', 'pdf_file', 'created_at']
        read_only_fields = ['id', 'created_at']
