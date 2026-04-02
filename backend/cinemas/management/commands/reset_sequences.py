"""
Management command: reset_sequences
Dong bo lai PostgreSQL sequences de tranh loi IntegrityError khi insert.
Usage: python manage.py reset_sequences
"""
from django.core.management.base import BaseCommand
from django.db import connection


TABLES = [
    'cinemas_cinema',
    'cinemas_screenroom',
    'cinemas_movie',
    'cinemas_showtime',
    'cinemas_brand',
    'cinemas_amenity',
    'cinemas_cinemaamenity',
    'users_user',
]


class Command(BaseCommand):
    help = 'Reset PostgreSQL sequences to MAX(id) for all main tables'

    def handle(self, *args, **options):
        with connection.cursor() as cur:
            for table in TABLES:
                # Kiem tra sequence co ton tai khong
                seq = f'{table}_id_seq'
                cur.execute(
                    "SELECT EXISTS(SELECT 1 FROM pg_sequences WHERE sequencename = %s)",
                    [seq]
                )
                exists = cur.fetchone()[0]
                if not exists:
                    self.stdout.write(self.style.WARNING(f'  skip: sequence {seq} not found'))
                    continue

                # Lay MAX(id) hien tai
                cur.execute(f'SELECT COALESCE(MAX(id), 1) FROM "{table}"')
                max_id = cur.fetchone()[0]

                # Reset sequence
                cur.execute(f"SELECT setval('{seq}', {max_id})")
                self.stdout.write(
                    self.style.SUCCESS(f'  ✓  {seq} → {max_id}')
                )

        self.stdout.write(self.style.SUCCESS('\nAll sequences reset successfully!'))
