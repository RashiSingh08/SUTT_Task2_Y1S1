from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

class User(AbstractUser):
    phone = models.CharField(max_length = 15, blank = True, null = True)
    hostel = models.CharField(max_length = 50, blank = True, null = True)
    join_year = models.PositiveSmallIntegerField(null = True, blank = True, editable = False)
    # We gotta take join year from email id of the user.
    # Can't have them entering false years to get seniority benefits, can we...

    def save(self, *args, **kwargs):
        if self.email.startswith("f") and self.email[1:5].isdigit():
            self.join_year = int(self.email[1:5])
        super().save(*args, **kwargs)

    @property
    def year(self):
        if self.join_year is None:
            return None
        today = timezone.localdata()
        session = today.year if today.month <= 7 else today.year - 1
        if((session - self.join_year <= 0) or (session - self.join_year > 5)):
            return None
        return session - self.join_year

class Destination(models.Model):
    name = models.CharField(max_length = 100, unique = True)

    def __str__(self):
        return self.name

class Trip(models.Model):
    class Slot(models.TextChoices):
        MORNING = 'MORNING', 'Morning', 'morning'
        AFTERNOON = 'AFTERNOON', 'Afternoon', 'afternoon'
        EVENING = 'EVENING', 'Evening', 'evening'
        NIGHT = 'NIGHT', 'Night', 'night'
        # Four timeslots is pretty generous, but having a late night/early morning 
        # slot would be nice too, I feel... There are always pesky late night trains/flights...

    destinations = models.ForeignKey(Destination, on_delete = models.PROTECT)
    date = models.DateField()
    Shift = models.CharField(max_length = 22, choices = Slot.choices)

    class Meta:
        abstract = True

    def clean(self):
        super().clean()
        if self.date is None:
            return
        saved_data = type(self).objects.filter(pk = self.pk).values_list("date", flat = True).first()
        if self.date != saved_data and self.date < timezone.localdate():
            raise ValidationError("Date cannot be in the past.")

class Cab(Trip):
    driver_name = models.CharField(max_length = 44)
    seats = models.PositiveSmallIntegerField(validators(MinValueValidator(1), MaxValueValidator(7)))
    fare = models.PositiveIntegerField()
    dispatched_at = models.DateTimeField(blank = True, null = True)
    # one trouble I encounter here is validators not being defined??
    # Like boilerplate missed something huh...

    class Meta:
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(condition=Q(seats__gte=1, seats__lte=4), name="cab_seats_1_to_4"),
            models.UniqueConstraint(fields=["driver_name", "date", "slot"], name="one_cab_per_driver_slot"),
        ]
        # Cnstraints are the rules the database itself enforces...
        # We make them here once and then we dont have to worry about anything in the code yonder...

    def __str__(self):
        return f"{self.driver_name} to our destination {self.destination} on {self.date} {self.get_Slot_display()}"

class RideRequest(Trip):
    class Status(models.TextChoices):
        WAITING = 'WAITING', 'Waiting', 'waiting'
        DISPATCHED = 'DISPATCHED', 'Dispatched', 'dispatched'
        CANCELLED = 'CANCELLED', 'Cancelled', 'cancelled'
        # One thing I havent thought of is, who's cancelling??
        # Like, can the driver cancel??
        # Should I give them this power...
        # Also, for students and drivers, there certainly needs to be cancelling only 12 hours before journy
        # No take backs after that unless medical emergencies, of course... Seems fair...

    student = models.ForeignKey(User, on_delete = models.PROTECT, related_name = "requester")
    status = models.CharField(max_length = 22, choices = Status.choices, default = Status.WAITING)
    cab = models.ForeignKey(Cab, on_delete = models.PROTECT, blank = True, null = True, related_name = "Ride")
    fare_share = models.PositiveIntegerField(max_digits = 11, decimal_digits = 2,blank = True, null = True)
    created_at = models.DateTimeField(auto_now_add = True)

    class Meta:
        ordering = ["created_at", "id"]  
        # oldest first; id breaks exact ties
        constraints = [
            models.UniqueConstraint(  
                # one WAITING request per student per trip
                # One reason to only allow BITS IDs. No "scalpers" or mistakes like booking something wrong
                fields=["student", "destination", "date", "slot"],
                condition=Q(status="waiting"),  
                # cancelled and old rows don't count
                name="one_waiting_request_per_trip",
            ),
            models.CheckConstraint(  # a request has a cab only if it is dispatched
                condition=Q(status="dispatched", cab__isnull=False)
                | Q(status__in=["waiting", "cancelled"], cab__isnull=True),
                name="cab_only_when_dispatched",
            ),
        ]

    def __str__(self):
        return f"{self.student} to {self.destination}, {self.date} {self.get_slot_display()}"
    
    

        

        




    

