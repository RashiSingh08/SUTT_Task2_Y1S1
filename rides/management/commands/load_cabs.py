import json
from datetime import date

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from rides.models import Cab, Destination


class Command(BaseCommand): 
    help = "Load them up. Destinations and Cabs. From a JSON file."

    def add_arguments(self, parser):
        parser.add_argument("path")  

    def handle(self, *args, **options):  
        try:
            with open(options["path"], encoding="utf-8") as file:  
                # closes itself afterwards
                data = json.load(file)  
            desti, cabcab = data["destinations"], data["cabs"]  
            # the two lists we expect
        except (OSError, ValueError, KeyError, TypeError) as error: 
            raise CommandError(f"Could not read file: {error}")

        for name in desti:
            Destination.objects.get_or_create(name=name)  
            # creates only if missing

        added = skipped = 0  # counters for the summary
        for number, row in enumerate(cabcab, start=1):  
            try:
                driver = row["driver"].strip()  # remove stray spaces
                # They were so very unpleasant to deal with in C too
                day = date.fromisoformat(row["date"])  
                if Cab.objects.filter(driver_name=driver, date=day, slot=row["slot"]).exists():
                    self.stdout.write(f"Row {number}: already loaded, skipped")  
                    # safe to re-run
                    skipped += 1
                    continue
                cab = Cab(
                    driver_name=driver,
                    destination=Destination.objects.get(name=row["destination"]),  
                    slot=row["slot"],
                    seats=row["seats"],
                    fare=row["fare"],
                )
                cab.full_clean()  
                # run every validation; save() alone would not save the world
                cab.save()
                added += 1
            except KeyError as error:  
                # Again, a field is missing
                self.stderr.write(f"Row {number}: missing field {error}")
                skipped += 1
            except (AttributeError, TypeError, ValueError, ValidationError, Destination.DoesNotExist) as error:
                self.stderr.write(f"Row {number}: {error}")  
                skipped += 1

        self.stdout.write(self.style.SUCCESS(f"Added {added}, skipped {skipped}."))