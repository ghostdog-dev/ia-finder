"""Check if CMS tables exist in the database."""
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "Check CMS tables and migration state"

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # List all tables
            cursor.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_name LIKE 'cms_%' "
                "ORDER BY table_name"
            )
            cms_tables = [row[0] for row in cursor.fetchall()]

            # Check django_migrations for cms
            cursor.execute(
                "SELECT app, name, applied FROM django_migrations "
                "WHERE app = 'cms' ORDER BY applied"
            )
            cms_migrations = cursor.fetchall()

        self.stdout.write(f"\n=== CMS Tables in DB ({len(cms_tables)}) ===")
        for t in cms_tables:
            self.stdout.write(f"  {t}")
        if not cms_tables:
            self.stdout.write("  NONE — tables are missing!")

        self.stdout.write(f"\n=== django_migrations for cms ({len(cms_migrations)}) ===")
        for app, name, applied in cms_migrations:
            self.stdout.write(f"  [{app}] {name} @ {applied}")
        if not cms_migrations:
            self.stdout.write("  NONE — no migration records")
