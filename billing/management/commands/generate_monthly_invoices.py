import uuid
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from hiring.models import Employee
from billing.models import Invoice
from accounts.email import send_invoice_generated


class Command(BaseCommand):
    help = 'Generate monthly invoices for active employees'

    def handle(self, *args, **options):
        today = timezone.now().date()
        first_day = today.replace(day=1)

        employees = Employee.objects.filter(
            status='active',
        ).exclude(last_invoiced_date__gte=first_day)

        count = 0
        for emp in employees:
            client = emp.client
            amount = emp.monthly_rate
            invoice_number = f'INV-{uuid.uuid4().hex[:8].upper()}'

            Invoice.objects.create(
                client=client,
                invoice_number=invoice_number,
                amount=amount,
                due_date=first_day + timedelta(days=30),
                description=f'Monthly fee for {emp.candidate.full_name}',
            )

            send_invoice_generated(
                client_email=client.user.email,
                client_name=client.full_name or client.user.email,
                invoice_number=invoice_number,
                amount=amount,
            )

            emp.last_invoiced_date = today
            emp.save()
            count += 1

        self.stdout.write(self.style.SUCCESS(f'Generated {count} invoices'))
