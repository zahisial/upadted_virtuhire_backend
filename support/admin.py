from django.contrib import admin
from .models import SupportTicket, TicketReply

@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ['subject', 'user', 'category', 'status', 'assigned_to', 'created_at']
    list_filter = ['category', 'status']
    list_editable = ['status', 'assigned_to']
    search_fields = ['subject', 'user__email']

@admin.register(TicketReply)
class TicketReplyAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'user', 'is_admin', 'created_at']
