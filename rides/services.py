"""Business rules. Views call these, so preview and dispatch share one query."""
from django.db import transaction

from .models import RideRequest


def waiting_queue(destination, date, slot):
    # Earlier join year = more senior. id breaks exact timestamp ties.
    return RideRequest.objects.filter(
        destination=destination, date=date, slot=slot,
        status=RideRequest.Status.WAITING,
    ).order_by("student__profile__join_year", "created_at", "id")


def preview(cab):
    return waiting_queue(cab.destination, cab.date, cab.slot)[: cab.seats]


@transaction.atomic
def dispatch(cab_id):
    # TODO 1: lock the cab row (select_for_update); stop if already dispatched
    # TODO 2: lock and take the first `seats` requests from the queue
    # TODO 3: mark them assigned, split the fare, set dispatched_at
    # TODO 4: send emails with transaction.on_commit
    # Note: SQLite ignores select_for_update, so test this on PostgreSQL.
    raise NotImplementedError
