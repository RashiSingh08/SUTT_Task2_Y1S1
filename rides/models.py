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



