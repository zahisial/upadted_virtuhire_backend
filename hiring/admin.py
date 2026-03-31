from django.contrib import admin
from .models import HiringRequest, Shortlist, InterviewRequest, Employee

@admin.register(HiringRequest)
class HiringRequestAdmin(admin.ModelAdmin):
    list_display = ['client', 'category', 'work_type', 'employee_count', 'status', 'created_at']
    list_filter = ['category', 'work_type', 'status']

@admin.register(Shortlist)
class ShortlistAdmin(admin.ModelAdmin):
    list_display = ['hiring_request', 'candidate', 'created_at']

@admin.register(InterviewRequest)
class InterviewRequestAdmin(admin.ModelAdmin):
    list_display = ['hiring_request', 'candidate', 'status', 'scheduled_at', 'created_at']
    list_filter = ['status']
    list_editable = ['status', 'scheduled_at']

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'client', 'status', 'monthly_rate', 'start_date', 'replacement_requested']
    list_filter = ['status', 'replacement_requested']
