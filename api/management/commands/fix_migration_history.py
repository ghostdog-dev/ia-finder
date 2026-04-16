"""Fix inconsistent migration history.

Records missing migration entries in django_migrations table
when tables already exist but migrations weren't tracked.
"""

from django.apps import apps
from django.core.management.base import BaseCommand
from django.db import connection
from django.db.migrations.loader import MigrationLoader


class Command(BaseCommand):
    help = "Fix inconsistent migration history by recording unapplied migrations for existing tables"

    def handle(self, *args, **options):
        loader = MigrationLoader(connection, ignore_no_migrations=True)
        applied = loader.applied_migrations

        # Apps whose tables exist in DB but migrations may not be recorded
        apps_to_fix = ["sites", "socialaccount"]

        with connection.cursor() as cursor:
            # Get existing tables
            tables = connection.introspection.table_names(cursor)

            for app_label in apps_to_fix:
                if app_label not in loader.migrated_apps:
                    continue

                app_migrations = sorted(
                    loader.disk_migrations.keys(),
                    key=lambda k: k[1],
                )
                app_migrations = [(a, n) for a, n in app_migrations if a == app_label]

                for app, name in app_migrations:
                    if (app, name) in applied:
                        self.stdout.write(f"  OK: {app}.{name}")
                        continue

                    cursor.execute(
                        "INSERT INTO django_migrations (app, name, applied) "
                        "VALUES (%s, %s, NOW())",
                        [app, name],
                    )
                    self.stdout.write(
                        self.style.WARNING(f"  FIXED: {app}.{name} recorded (faked)")
                    )

        self.stdout.write(self.style.SUCCESS("Migration history fix complete"))
