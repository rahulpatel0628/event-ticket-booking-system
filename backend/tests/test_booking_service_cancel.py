import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.core.exceptions import (
    BookingAlreadyCancelledError,
    BookingNotFoundError,
    CancellationNotAllowedError,
    NotBookingOwnerError,
)
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.services.booking_service import BookingService

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


def make_service(db_session) -> BookingService:
    return BookingService(BookingRepository(db_session), EventRepository(db_session))


def make_user(db_session):
    return UserRepository(db_session).create(
        name="Rahul Patel",
        email=f"user-{uuid.uuid4().hex[:8]}@example.com",
        password_hash="not-a-real-hash",
    )


def make_event(db_session, seats=10):
    return EventRepository(db_session).create(
        event_code=f"BC-{uuid.uuid4().hex[:8].upper()}",
        name="Cancel Show",
        venue="Hall",
        category="concert",
        event_datetime=NOW + timedelta(days=30),
        ticket_price=Decimal("100.00"),
        available_seats=seats,
    )


def seats_now(db_session, event) -> int:
    db_session.refresh(event)
    return event.available_seats


def test_cancel_marks_booking_cancelled_and_restores_seats(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10)
    booking = service.book_tickets(user.id, event.id, 4, now=NOW)
    assert seats_now(db_session, event) == 6

    cancelled = service.cancel_booking(user.id, booking.id, now=NOW)

    assert cancelled.id == booking.id
    assert cancelled.status == "cancelled"
    assert cancelled.total_price == Decimal("400.00")
    assert seats_now(db_session, event) == 10


def test_cancelling_twice_is_rejected_and_restores_seats_once(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10)
    booking = service.book_tickets(user.id, event.id, 4, now=NOW)
    service.cancel_booking(user.id, booking.id, now=NOW)

    with pytest.raises(BookingAlreadyCancelledError):
        service.cancel_booking(user.id, booking.id, now=NOW)

    assert seats_now(db_session, event) == 10


def test_only_the_cancelled_bookings_tickets_are_restored(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10)
    first = service.book_tickets(user.id, event.id, 2, now=NOW)
    second = service.book_tickets(user.id, event.id, 3, now=NOW)
    assert seats_now(db_session, event) == 5

    service.cancel_booking(user.id, first.id, now=NOW)

    assert seats_now(db_session, event) == 7
    db_session.refresh(second)
    assert second.status == "confirmed"


def test_other_user_cannot_cancel(db_session):
    service = make_service(db_session)
    owner = make_user(db_session)
    intruder = make_user(db_session)
    event = make_event(db_session, seats=10)
    booking = service.book_tickets(owner.id, event.id, 2, now=NOW)

    with pytest.raises(NotBookingOwnerError):
        service.cancel_booking(intruder.id, booking.id, now=NOW)

    db_session.refresh(booking)
    assert booking.status == "confirmed"
    assert seats_now(db_session, event) == 8


def test_cancel_after_event_started_is_rejected(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10)
    booking = service.book_tickets(user.id, event.id, 2, now=NOW)

    with pytest.raises(CancellationNotAllowedError):
        service.cancel_booking(user.id, booking.id, now=NOW + timedelta(days=31))

    db_session.refresh(booking)
    assert booking.status == "confirmed"
    assert seats_now(db_session, event) == 8


def test_cancel_exactly_at_event_start_is_rejected(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10)
    booking = service.book_tickets(user.id, event.id, 2, now=NOW)

    with pytest.raises(CancellationNotAllowedError):
        service.cancel_booking(user.id, booking.id, now=event.event_datetime)


def test_cancel_missing_booking_raises_not_found(db_session):
    service = make_service(db_session)
    user = make_user(db_session)

    with pytest.raises(BookingNotFoundError):
        service.cancel_booking(user.id, 2_000_000_000, now=NOW)