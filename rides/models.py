from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone


def not_in_past(value):
    if value < timezone.localdate():
        raise ValidationError("Date cannot be in the past.")


class Slot(models.TextChoices):
    MORNING = "morning", "Morning"
    AFTERNOON = "afternoon", "Afternoon"
    EVENING = "evening", "Evening"
    NIGHT = "night", "Night"


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)
    hostel = models.CharField(max_length=50)
    join_year = models.PositiveSmallIntegerField()  # parsed from the email


class Destination(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Cab(models.Model):
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT)
    date = models.DateField(validators=[not_in_past])
    slot = models.CharField(max_length=10, choices=Slot)
    driver_name = models.CharField(max_length=100)
    seats = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(4)])
    fare = models.DecimalField(max_digits=8, decimal_places=2)
    dispatched_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["date", "id"]
        permissions = [("coordinate", "Can use the coordinator panel")]
        constraints = [models.CheckConstraint(
            condition=Q(seats__gte=1, seats__lte=4), name="cab_seats_1_to_4")]

    def __str__(self):
        return f"{self.driver_name}: {self.destination}, {self.date} {self.slot}"


class RideRequest(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting"
        ASSIGNED = "assigned"
        CANCELLED = "cancelled"

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.PROTECT)
    date = models.DateField(validators=[not_in_past])
    slot = models.CharField(max_length=10, choices=Slot)
    status = models.CharField(max_length=10, choices=Status, default=Status.WAITING)
    cab = models.ForeignKey(Cab, null=True, blank=True, on_delete=models.PROTECT,
                            related_name="passengers")
    fare_share = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["student", "destination", "date", "slot"],
            condition=Q(status="waiting"), name="one_waiting_request_per_trip")]
        indexes = [models.Index(fields=["destination", "date", "slot", "status"])]
