from django.db import models
from accounts.models import ClientProfile


class Contract(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('signed', 'Signed'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]

    client = models.ForeignKey(ClientProfile, on_delete=models.CASCADE, related_name='contracts')
    version = models.CharField(max_length=20, default='1.0')
    language = models.CharField(max_length=5, default='en', choices=[('en', 'English'), ('ar', 'Arabic')])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    signature_data = models.TextField(blank=True)
    signed_at = models.DateTimeField(null=True, blank=True)
    pdf_file = models.FileField(upload_to='contracts/pdfs/', blank=True, null=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Contract {self.version} - {self.client} ({self.status})'
