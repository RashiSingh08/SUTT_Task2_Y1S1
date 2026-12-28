from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from . import services
from .forms import CabForm, ProfileForm, RideRequestForm
from .models import Cab, RideRequest
from django.utils.http import url_has_allowed_host_and_scheme
from .decorators import profile_required



def coordinator(view):
    check = permission_required("rides.coordinate", raise_exception=True)
    return login_required(check(view))


@login_required
def onboarding(request):
    form = ProfileForm(request.POST or None)
    # TODO: set user and join_year from the email, save, redirect
    return render(request, "rides/form.html", {"form": form, "title": "Your details"})


@login_required
def trip_board(request):
    cabs = Cab.objects.select_related("destination")
    # TODO: annotate waiting and filled counts
    return render(request, "rides/trip_board.html", {"cabs": cabs})


@login_required
def new_request(request):
    # TODO: require a Profile first
    form = RideRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ride = form.save(commit=False)
        ride.student = request.user
        ride.save()
        return redirect("rides:my_requests")
    return render(request, "rides/form.html", {"form": form, "title": "New request"})


@login_required
def my_requests(request):
    rides = RideRequest.objects.filter(student=request.user).select_related("destination")
    # TODO: add queue position for waiting requests
    return render(request, "rides/my_requests.html", {"rides": rides})


def own_waiting(request, pk):
    return get_object_or_404(RideRequest, pk=pk, student=request.user,
                             status=RideRequest.Status.WAITING)


@login_required
def edit_request(request, pk):
    form = RideRequestForm(request.POST or None, instance=own_waiting(request, pk))
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("rides:my_requests")
    return render(request, "rides/form.html", {"form": form, "title": "Edit request"})


@login_required
def cancel_request(request, pk):
    ride = own_waiting(request, pk)
    if request.method == "POST":
        ride.status = RideRequest.Status.CANCELLED
        ride.save(update_fields=["status"])
        return redirect("rides:my_requests")
    return render(request, "rides/confirm_cancel.html", {"ride": ride})


@login_required
def my_cab(request):
    rides = (RideRequest.objects.filter(student=request.user, cab__isnull=False)
             .select_related("cab__destination")
             .prefetch_related("cab__passengers__student__profile"))
    return render(request, "rides/my_cab.html", {"rides": rides})


@coordinator
def dashboard(request):
    # TODO: counts with annotate() / aggregate()
    cabs = Cab.objects.select_related("destination")
    return render(request, "rides/dashboard.html", {"cabs": cabs})


@coordinator
def cab_edit(request, pk=None):
    cab = get_object_or_404(Cab, pk=pk) if pk else None
    form = CabForm(request.POST or None, instance=cab)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("rides:dashboard")
    return render(request, "rides/form.html", {"form": form, "title": "Cab"})


@coordinator
def preview(request, pk):
    cab = get_object_or_404(Cab, pk=pk, dispatched_at=None)
    return render(request, "rides/preview.html",
                  {"cab": cab, "rides": services.preview(cab).select_related("student")})


@coordinator
def dispatch(request, pk):
    if request.method == "POST":
        services.dispatch(pk)
    return redirect("rides:dashboard")

# TODO: delete cab; add, edit and delete destinations
