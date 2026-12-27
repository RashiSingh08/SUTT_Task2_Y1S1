from django.urls import path

from . import views

app_name = "rides"

urlpatterns = [
    path("", views.trip_board, name="trip_board"),
    path("onboarding/", views.onboarding, name="onboarding"),
    path("requests/", views.my_requests, name="my_requests"),
    path("requests/new/", views.new_request, name="new_request"),
    path("requests/<int:pk>/edit/", views.edit_request, name="edit_request"),
    path("requests/<int:pk>/cancel/", views.cancel_request, name="cancel_request"),
    path("my-cab/", views.my_cab, name="my_cab"),
    path("coordinator/", views.dashboard, name="dashboard"),
    path("coordinator/cabs/new/", views.cab_edit, name="cab_new"),
    path("coordinator/cabs/<int:pk>/edit/", views.cab_edit, name="cab_edit"),
    path("coordinator/cabs/<int:pk>/preview/", views.preview, name="preview"),
    path("coordinator/cabs/<int:pk>/dispatch/", views.dispatch, name="dispatch"),
]
