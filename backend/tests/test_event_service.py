from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.core.exceptions import EventCodeAlreadyExistsError
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate
from app.services.event_service import EventService


from app.repositories.booking_repository import BookingRepository

def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def make_data(**overrides) -> EventCreate:
    values = {
        "event_code": "SVC-001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "event_datetime": datetime.now(timezone.utc) + timedelta(days=30),
        "ticket_price": Decimal("499.50"),
        "available_seats": 100,
    }
    values.update(overrides)
    return EventCreate(**values)


def test_create_event_saves_and_returns_event(db_session):
    service = make_service(db_session)

    event = service.create_event(make_data())

    assert event.id is not None
    assert event.event_code == "SVC-001"
    assert event.name == "Rock Night"
    assert event.ticket_price == Decimal("499.50")
    assert event.available_seats == 100


def test_create_event_rejects_duplicate_event_code(db_session):
    service = make_service(db_session)
    service.create_event(make_data(event_code="DUP-001"))

    with pytest.raises(EventCodeAlreadyExistsError):
        service.create_event(make_data(event_code="DUP-001", name="Another Event"))


def test_create_event_allows_different_codes(db_session):
    service = make_service(db_session)

    first = service.create_event(make_data(event_code="DIFF-001"))
    second = service.create_event(make_data(event_code="DIFF-002"))

    assert first.id != second.id