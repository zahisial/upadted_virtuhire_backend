from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('client', 'Client'),
        ('candidate', 'Candidate'),
        ('admin', 'Admin'),
    ]

    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    otp_code = models.CharField(max_length=6, blank=True)
    otp_created_at = models.DateTimeField(null=True, blank=True)
    is_email_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email


class ClientProfile(models.Model):
    ACCOUNT_TYPE_CHOICES = [
        ('individual', 'Individual'),
        ('corporate', 'Corporate'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPE_CHOICES, default='individual')

    # Common
    full_name = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    # Individual fields
    emirates_id = models.FileField(upload_to='clients/emirates_id/', blank=True, null=True)
    emirates_id_number = models.CharField(max_length=50, blank=True)
    emirates_id_expiry = models.DateField(null=True, blank=True)

    # Corporate fields
    company_name = models.CharField(max_length=200, blank=True)
    trade_license = models.FileField(upload_to='clients/trade_license/', blank=True, null=True)
    trade_license_number = models.CharField(max_length=50, blank=True)
    trade_license_expiry = models.DateField(null=True, blank=True)
    vat_number = models.CharField(max_length=50, blank=True)
    contact_person = models.CharField(max_length=200, blank=True)

    # Billing
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    stripe_payment_method_id = models.CharField(max_length=100, blank=True)
    auto_billing = models.BooleanField(default=True)
    billing_address = models.TextField(blank=True)

    # Contract
    contract_signed = models.BooleanField(default=False)
    contract_signed_at = models.DateTimeField(null=True, blank=True)
    contract_pdf = models.FileField(upload_to='clients/contracts/', blank=True, null=True)
    signature_image = models.TextField(blank=True)  # Base64 signature data

    # Status
    is_onboarded = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.account_type == 'corporate':
            return self.company_name or self.user.email
        return self.full_name or self.user.email
