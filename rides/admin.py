from django.contrib import admin

from .models import Cab, Destination, Profile, RideRequest

admin.site.register([Cab, Destination, Profile])


@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = ["student", "destination", "date", "slot", "status"]
    list_filter = ["status", "destination", "slot"]
    actions = ["cancel_selected"]

    @admin.action(description="Cancel selected waiting requests")
    def cancel_selected(self, request, queryset):
        queryset.filter(status="waiting").update(status="cancelled")
