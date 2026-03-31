from django.contrib import admin
from .models import CandidateProfile

@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'category', 'work_preference', 'status', 'rating', 'is_featured', 'is_priority', 'created_at']
    list_filter = ['category', 'work_preference', 'status', 'is_featured', 'is_priority']
    search_fields = ['full_name', 'user__email', 'skills']
    list_editable = ['status', 'is_featured', 'is_priority']