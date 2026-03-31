from rest_framework import serializers
from .models import SupportTicket, TicketReply


class TicketReplySerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)

    class Meta:
        model = TicketReply
        fields = ['id', 'user', 'user_email', 'message', 'is_admin', 'created_at']
        read_only_fields = ['id', 'user', 'is_admin', 'created_at']


class SupportTicketSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    replies = TicketReplySerializer(many=True, read_only=True)

    class Meta:
        model = SupportTicket
        fields = ['id', 'user', 'user_email', 'category', 'subject', 'message',
                  'status', 'assigned_to', 'replies', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at', 'user']
