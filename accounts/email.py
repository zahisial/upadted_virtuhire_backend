import random
import logging
from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp_email(email, otp_code):
    """Send OTP verification email."""
    try:
        send_mail(
            subject='VirtuHire — Your Verification Code',
            message=f'Your VirtuHire verification code is: {otp_code}\n\nThis code expires in 10 minutes.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f'Failed to send OTP to {email}: {e}')
        return False


def send_hire_confirmation(client_email, client_name, candidate_name, role, monthly_rate):
    """Notify client that hiring is confirmed."""
    try:
        send_mail(
            subject='VirtuHire — Hiring Confirmed',
            message=(
                f'Dear {client_name},\n\n'
                f'Your hiring has been confirmed!\n\n'
                f'Employee: {candidate_name}\n'
                f'Role: {role}\n'
                f'Monthly Rate: {monthly_rate} AED\n\n'
                f'You can manage your employee from your dashboard.\n\n'
                f'Best regards,\nVirtuHire Team'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[client_email],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f'Failed to send hire confirmation to {client_email}: {e}')


def send_interview_request_notification(client_email, candidate_name, client_name):
    """Notify admin + client about interview request."""
    try:
        # Notify admin
        send_mail(
            subject=f'VirtuHire — New Interview Request from {client_name}',
            message=(
                f'Client {client_name} ({client_email}) has requested an interview with {candidate_name}.\n\n'
                f'Please schedule the interview and update the status in the admin panel.'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.ADMIN_EMAIL],
            fail_silently=True,
        )
        # Confirm to client
        send_mail(
            subject='VirtuHire — Interview Request Received',
            message=(
                f'Dear {client_name},\n\n'
                f'Your interview request for {candidate_name} has been received.\n'
                f'Our team will coordinate the interview within 24 hours.\n\n'
                f'Best regards,\nVirtuHire Team'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[client_email],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f'Failed to send interview notification: {e}')


def send_invoice_generated(client_email, client_name, invoice_number, amount):
    """Notify client about new invoice."""
    try:
        send_mail(
            subject=f'VirtuHire — Invoice {invoice_number}',
            message=(
                f'Dear {client_name},\n\n'
                f'A new invoice has been generated:\n\n'
                f'Invoice: {invoice_number}\n'
                f'Amount: {amount} AED\n\n'
                f'Payment is due within 30 days. You can view and download the invoice from your dashboard.\n\n'
                f'Best regards,\nVirtuHire Team'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[client_email],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f'Failed to send invoice email to {client_email}: {e}')


def send_welcome_email(email, name):
    """Welcome email after registration."""
    try:
        send_mail(
            subject='Welcome to VirtuHire',
            message=(
                f'Dear {name or "there"},\n\n'
                f'Welcome to VirtuHire! Your account has been created successfully.\n\n'
                f'Next steps:\n'
                f'1. Sign the service agreement\n'
                f'2. Set up your payment method\n'
                f'3. Browse and hire talent\n\n'
                f'Best regards,\nVirtuHire Team'
            ),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )
    except Exception as e:
        logger.error(f'Failed to send welcome email to {email}: {e}')
