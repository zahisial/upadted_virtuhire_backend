from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, ClientProfile


class ClientProfileInline(admin.StackedInline):
    model = ClientProfile
    can_delete = False
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'role', 'is_email_verified', 'is_active', 'created_at']
    list_filter = ['role', 'is_email_verified', 'is_active']
    search_fields = ['email', 'phone']
    ordering = ['-created_at']
    inlines = [ClientProfileInline]

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Info', {'fields': ('phone', 'role')}),
        ('Status', {'fields': ('is_active', 'is_staff', 'is_superuser', 'is_email_verified')}),
        ('OTP', {'fields': ('otp_code', 'otp_created_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'role'),
        }),
    )


@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'account_type', 'full_name', 'company_name', 'contract_signed', 'is_onboarded']
    list_filter = ['account_type', 'contract_signed', 'is_onboarded']
    search_fields = ['full_name', 'company_name', 'user__email']
