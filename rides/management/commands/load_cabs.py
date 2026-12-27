import csv

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand

from rides.models import Cab, Destination


class Command(BaseCommand):
    help = "Load cabs from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument("path")

    def handle(self, *args, path, **options):
        with open(path, newline="") as f:
            for line, row in enumerate(csv.DictReader(f), start=2):
                try:
                    dest, _ = Destination.objects.get_or_create(name=row["destination"].strip())
                    key = {"destination": dest, "date": row["date"], "slot": row["slot"],
                           "driver_name": row["driver_name"]}
                    if Cab.objects.filter(**key).exists():
                        continue
                    cab = Cab(**key, seats=row["seats"], fare=row["fare"])
                    cab.full_clean()
                    cab.save()
                except (KeyError, ValueError, AttributeError, ValidationError) as e:
                    self.stderr.write(f"Line {line} skipped: {e}")
