import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.core.exceptions import (
    EventAlreadyStartedError,
    EventNotFoundError,
    InsufficientSeatsError,
    InvalidTicketCountError,
)
from app.models.booking import Booking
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


def make_event(db_session, *, seats=10, price="499.50", starts_at=None):
    return EventRepository(db_session).create(
        event_code=f"BS-{uuid.uuid4().hex[:8].upper()}",
        name="Rock Night",
        venue="City Arena",
        category="concert",
        event_datetime=starts_at or NOW + timedelta(days=30),
        ticket_price=Decimal(price),
        available_seats=seats,
    )


def booking_count(db_session, event_id: int) -> int:
    return db_session.scalar(
        select(func.count()).select_from(Booking).where(Booking.event_id == event_id)
    )


def test_book_one_ticket_creates_confirmed_booking(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session)

    booking = service.book_tickets(user.id, event.id, 1, now=NOW)

    assert booking.id is not None
    assert booking.user_id == user.id
    assert booking.event_id == event.id
    assert booking.tickets == 1
    assert booking.unit_price_at_booking == Decimal("499.50")
    assert booking.total_price == Decimal("499.50")
    assert booking.status == "confirmed"
    db_session.refresh(event)
    assert event.available_seats == 9


def test_book_multiple_tickets_calculates_total_and_decrements_seats(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10, price="499.50")

    booking = service.book_tickets(user.id, event.id, 3, now=NOW)

    assert booking.tickets == 3
    assert booking.total_price == Decimal("1498.50")
    db_session.refresh(event)
    assert event.available_seats == 7


def test_book_all_remaining_seats_is_allowed(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=4)

    service.book_tickets(user.id, event.id, 4, now=NOW)

    db_session.refresh(event)
    assert event.available_seats == 0


def test_two_bookings_accumulate(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=10)

    service.book_tickets(user.id, event.id, 2, now=NOW)
    service.book_tickets(user.id, event.id, 5, now=NOW)

    db_session.refresh(event)
    assert event.available_seats == 3
    assert booking_count(db_session, event.id) == 2


def test_price_snapshot_survives_later_price_change(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, price="100.00")
    booking = service.book_tickets(user.id, event.id, 2, now=NOW)

    event.ticket_price = Decimal("999.00")
    db_session.flush()

    assert booking.unit_price_at_booking == Decimal("100.00")
    assert booking.total_price == Decimal("200.00")


def test_over_capacity_is_rejected_without_changing_inventory(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=5)

    with pytest.raises(InsufficientSeatsError):
        service.book_tickets(user.id, event.id, 6, now=NOW)

    db_session.refresh(event)
    assert event.available_seats == 5
    assert booking_count(db_session, event.id) == 0


def test_sold_out_event_is_rejected(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=0)

    with pytest.raises(InsufficientSeatsError):
        service.book_tickets(user.id, event.id, 1, now=NOW)

    assert booking_count(db_session, event.id) == 0


def test_past_event_is_rejected_without_changing_inventory(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=5, starts_at=NOW - timedelta(days=1))

    with pytest.raises(EventAlreadyStartedError):
        service.book_tickets(user.id, event.id, 1, now=NOW)

    db_session.refresh(event)
    assert event.available_seats == 5
    assert booking_count(db_session, event.id) == 0


def test_event_starting_exactly_now_is_rejected(db_session):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, starts_at=NOW)

    with pytest.raises(EventAlreadyStartedError):
        service.book_tickets(user.id, event.id, 1, now=NOW)


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", True])
def test_invalid_ticket_count_is_rejected_without_changing_inventory(
    db_session, tickets
):
    service = make_service(db_session)
    user = make_user(db_session)
    event = make_event(db_session, seats=5)

    with pytest.raises(InvalidTicketCountError):
        service.book_tickets(user.id, event.id, tickets, now=NOW)

    db_session.refresh(event)
    assert event.available_seats == 5
    assert booking_count(db_session, event.id) == 0


def test_missing_event_raises_not_found(db_session):
    service = make_service(db_session)
    user = make_user(db_session)

    with pytest.raises(EventNotFoundError):
        service.book_tickets(user.id, 2_000_000_000, 1, now=NOW)