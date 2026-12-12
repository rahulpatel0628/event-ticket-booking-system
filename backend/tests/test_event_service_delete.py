from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
import uuid

from app.core.exceptions import EventHasBookingsError
from app.repositories.booking_repository import BookingRepository
from app.repositories.user_repository import UserRepository
from app.services.booking_service import BookingService

from app.core.exceptions import EventNotFoundError
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate
from app.services.event_service import EventService



def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def add(service: EventService, code: str):
    return service.create_event(
        EventCreate(
            event_code=code,
            name="To Delete",
            venue="Hall",
            category="concert",
            event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
            ticket_price=Decimal("100.00"),
            available_seats=10,
        )
    )


def test_delete_event_removes_it(db_session):
    service = make_service(db_session)
    event = add(service, "SD-001")

    service.delete_event(event.id)

    assert EventRepository(db_session).get_by_id(event.id) is None


def test_delete_event_frees_its_code_for_reuse(db_session):
    service = make_service(db_session)
    event = add(service, "SD-REUSE")
    service.delete_event(event.id)

    again = add(service, "SD-REUSE")

    assert again.id != event.id


def test_delete_missing_event_raises_not_found(db_session):
    service = make_service(db_session)

    with pytest.raises(EventNotFoundError):
        service.delete_event(2_000_000_000)

def book_one(db_session, event):
    user = UserRepository(db_session).create(
        name="Booker",
        email=f"user-{uuid.uuid4().hex[:8]}@example.com",
        password_hash="not-a-real-hash",
    )
    booking_service = BookingService(
        BookingRepository(db_session), EventRepository(db_session)
    )
    return user, booking_service.book_tickets(user.id, event.id, 1)


def test_delete_event_with_confirmed_booking_is_rejected(db_session):
    service = make_service(db_session)
    event = add(service, "SD-BOOKED")
    book_one(db_session, event)

    with pytest.raises(EventHasBookingsError):
        service.delete_event(event.id)

    assert EventRepository(db_session).get_by_id(event.id) is not None


def test_delete_event_with_cancelled_booking_is_still_rejected(db_session):
    service = make_service(db_session)
    event = add(service, "SD-CANCELLED")
    user, booking = book_one(db_session, event)
    BookingService(
        BookingRepository(db_session), EventRepository(db_session)
    ).cancel_booking(user.id, booking.id)

    with pytest.raises(EventHasBookingsError):
        service.delete_event(event.id)