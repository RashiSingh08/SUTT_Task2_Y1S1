from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Cab, Destination, RideRequest, User

@admin.register(User)
class TheStudentAdmin(UserAdmin):
    list_display = ['username', 'email', 'year', 'hostel', 'phone']
    fieldsets = (*(UserAdmin.fieldsets or ()), ("Student", {"fields": ("phone", "hostel")}))    # Extra edit section

admin.site.register(Destination)
# Default admin page seems enough I guess...

@admin.register(Cab)
class TheCabAdmin(admin.ModelAdmin):
    list_display = ["driver_name", "destination", "date", "slot", "seats", "fare", "dispatched_at"]
    list_filter = ["destination", "date", "slot"]  
    # sidebar filters we offer
    search_fields = ["driver_name"]  
    # Our very own search box
    list_select_related = ["destination"]  
    # fetch destinations in the same query

@admin.register(RideRequest)
class TheRideRequestAdmin(admin.ModelAdmin):
    list_display = ["student", "destination", "date", "slot", "status", "cab", "created_at"]
    list_filter = ["status", "destination", "date", "slot"]
    search_fields = ["student__username", "student__email"]  
    # __ follows the relation
    list_select_related = ["student", "destination", "cab__destination"]  
    # avoids extra queries per row
    actions = ["CancelTheRequests"]

    @admin.action(description = "Selected requests should be cancelled")
    def CancelTheRequests(self, request, queryset):
        count = queryset.filter(status=RideRequest.Status.WAITING).update(status=RideRequest.Status.CANCELLED)
        self.message_user(request, f"{count} request(s) were cancelled!")
        # Using request(s) feels pretty grown up. Newspaper vibes...

# Error is there?? --> Gotta fix some error with line... 36?? Check
# Gotta use capital letters for Cancelled and Waiting. From previous wala code...




