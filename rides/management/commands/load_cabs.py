import json
import csv
from datetime import date
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from rides.models import Cab, Destination

class Command(BaseCommand):
    help = "Load cabs from a file. JSON or CSv most times."
    def add_arguments(self, parser):
        parser.add_argument(path)
        # Something wrong with path here... Yellow squiggly lines. Check later...

    def handle(self, *args, **options):
        try:
            with open(options[path], encoding = "utf-8") as thefile:
                data = json.load(thefile)
            desti, cabcab = data[destinations], data[cabs]
            #WHy are there so many squiggly lines??
            # Why?!?! WWWHHYY?!?!
            # Baad mei syntax check karliyo, ladki...
        except (OSError, ValueError, KeyError, TypeError) as error:  # missing or broken file
            raise CommandError(f"Sorry for the inconvinience. Could not read the file: {error}")

        for name in desti:
            Destination.objects.get_or_create(name=name)  # creates only if missing

        added = skipped = 0  # counters for the summary
        for number, row in enumerate(cabcab, start=1):  # number rows from 1
            try:
                driver = row[driver].strip()  # remove stray spaces... 
                #Stray spaces were so troublesome in C...
                day = date.fromisoformat(row[date])
                if Cab.objects.filter(driver_name=driver, date=day, slot=row[slot]).exists():
                    self.stdout.write(f"Row {number}: already loaded, skipped")  # safe to re-run
                    skipped += 1
                    continue
                cab = Cab(
                    driver_name=driver,
                    destination=Destination.objects.get(name=row[destination]),  # must be a listed place
                    date=day,
                    slot=row[slot],
                    seats=row[seats],
                    fare=row[fare],
                )
                cab.full_clean()  # run every validation; save() alone would not
                cab.save()
                added += 1
            except KeyError as error:  # a field is missing
                self.stderr.write(f"Row {number}: missing field {error}")
                skipped += 1
            except (AttributeError, TypeError, ValueError, ValidationError, Destination.DoesNotExist) as error:
                self.stderr.write(f"Row {number}: {error}")  # bad value; carry on with the next row
                skipped += 1

        self.stdout.write(self.style.SUCCESS(f"Added {added}, skipped {skipped}."))

