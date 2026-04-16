"""One-time fix: delete fake formation and restore deleted formation."""

from django.core.management.base import BaseCommand
from api.models import Formation


class Command(BaseCommand):
    help = "Fix corrupted data from security test"

    def handle(self, *args, **options):
        # Delete the fake "Hacked" formation (id=5)
        deleted, _ = Formation.objects.filter(id=5, title='Hacked').delete()
        if deleted:
            self.stdout.write(self.style.SUCCESS("Deleted fake formation id=5"))
        else:
            self.stdout.write("Formation id=5 'Hacked' not found (already cleaned)")

        # Check formation id=1
        try:
            f = Formation.objects.get(id=1)
            if not f.is_active:
                f.is_active = True
                f.save(update_fields=['is_active'])
                self.stdout.write(self.style.SUCCESS(f"Reactivated formation id=1: {f.title}"))
            else:
                self.stdout.write(f"Formation id=1 exists and is active: {f.title}")
        except Formation.DoesNotExist:
            self.stdout.write(self.style.WARNING(
                "Formation id=1 was hard-deleted. Recreate it from Django Admin."
            ))

        self.stdout.write(self.style.SUCCESS("Data fix complete"))
