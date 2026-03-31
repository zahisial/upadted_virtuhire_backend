from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from notifications.models import Notification
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Check document expiries and create notifications'

    def handle(self, *args, **options):
        threshold = timezone.now().date() + timedelta(days=30)

        for user in User.objects.filter(client_profile__emirates_id_expiry__lte=threshold):
            if not Notification.objects.filter(user=user, type='expiry_emirates_id', read=False).exists():
                Notification.objects.create(
                    user=user,
                    title='Emirates ID Expiry Soon',
                    message=f'Your Emirates ID will expire on {user.client_profile.emirates_id_expiry}. Please update it.',
                    type='expiry_emirates_id',
                )

        for user in User.objects.filter(client_profile__trade_license_expiry__lte=threshold):
            if not Notification.objects.filter(user=user, type='expiry_trade_license', read=False).exists():
                Notification.objects.create(
                    user=user,
                    title='Trade License Expiry Soon',
                    message=f'Your trade license will expire on {user.client_profile.trade_license_expiry}. Please update it.',
                    type='expiry_trade_license',
                )

        self.stdout.write(self.style.SUCCESS('Expiry checks completed.'))
