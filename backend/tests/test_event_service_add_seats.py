from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.core.exceptions import EventNotFoundError
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate
from app.services.event_service import EventService


from app.repositories.booking_repository import BookingRepository

def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def add(service: EventService, code: str, seats: int):
    return service.create_event(
        EventCreate(
            event_code=code,
            name="Seat Test",
            venue="Hall",
            category="concert",
            event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
            ticket_price=Decimal("100.00"),
            available_seats=seats,
        )
    )


def test_add_seats_increases_available_seats(db_session):
    service = make_service(db_session)
    event = add(service, "AS-001", seats=10)

    updated = service.add_seats(event.id, 5)

    assert updated.id == event.id
    assert updated.available_seats == 15


def test_add_seats_accumulates(db_session):
    service = make_service(db_session)
    event = add(service, "AS-002", seats=10)

    service.add_seats(event.id, 5)
    updated = service.add_seats(event.id, 3)

    assert updated.available_seats == 18


def test_add_seats_to_sold_out_event(db_session):
    service = make_service(db_session)
    event = add(service, "AS-ZERO", seats=0)

    updated = service.add_seats(event.id, 20)

    assert updated.available_seats == 20


def test_add_seats_to_missing_event_raises_not_found(db_session):
    service = make_service(db_session)

    with pytest.raises(EventNotFoundError):
        service.add_seats(2_000_000_000, 5)