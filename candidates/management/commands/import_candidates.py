import csv
import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from candidates.models import CandidateProfile

User = get_user_model()


class Command(BaseCommand):
    help = 'Import candidates from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to CSV file')

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        if not os.path.exists(csv_file):
            self.stderr.write(f'File not found: {csv_file}')
            return

        imported = 0
        skipped = 0

        with open(csv_file, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                email = row['email'].strip()
                if User.objects.filter(email=email).exists():
                    self.stdout.write(f'Skipping existing user: {email}')
                    skipped += 1
                    continue
                try:
                    user = User.objects.create_user(
                        email=email,
                        password='Candidate@123',
                        phone=row['phone'].strip(),
                        role='candidate',
                    )
                    skills_raw = row.get('skills', '')
                    skills = [s.strip() for s in skills_raw.split(',') if s.strip()]
                    CandidateProfile.objects.create(
                        user=user,
                        full_name=row['full_name'].strip(),
                        phone=row['phone'].strip(),
                        location=row['location'].strip(),
                        category=row['category'].strip(),
                        work_preference=row['work_preference'].strip(),
                        experience=row['experience'].strip(),
                        skills=skills,
                        rating=float(row.get('rating', 0)),
                        status=row.get('status', 'pending').strip(),
                    )
                    imported += 1
                    self.stdout.write(self.style.SUCCESS(f'Imported: {row["full_name"]}'))
                except Exception as e:
                    self.stderr.write(f'Error importing {email}: {str(e)}')
                    skipped += 1

        self.stdout.write(self.style.SUCCESS(f'Done! Imported: {imported} | Skipped: {skipped}'))
