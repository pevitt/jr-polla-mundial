from django.core.management.base import BaseCommand

from apps.tournament.services import MatchService


class Command(BaseCommand):
    help = "Import World Cup matches from football-data.org"

    def handle(self, *args, **options):
        self.stdout.write("Importing matches...")
        created = MatchService.import_from_api()
        self.stdout.write(self.style.SUCCESS(f"Done — {created} new matches imported."))
