from django import forms

from .models import Cab, Destination, Profile, RideRequest


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["phone", "hostel"]


class RideRequestForm(forms.ModelForm):
    class Meta:
        model = RideRequest
        fields = ["destination", "date", "slot"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    # TODO: show a field error for a duplicate waiting request


class CabForm(forms.ModelForm):
    class Meta:
        model = Cab
        fields = ["destination", "date", "slot", "driver_name", "seats", "fare"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}


class DestinationForm(forms.ModelForm):
    class Meta:
        model = Destination
        fields = ["name"]
