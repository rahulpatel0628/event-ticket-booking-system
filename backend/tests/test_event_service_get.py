from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.core.exceptions import EventNotFoundError
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate
from app.services.event_service import EventService


def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def add(service: EventService, code: str, starts_at: datetime):
    return service.create_event(
        EventCreate(
            event_code=code,
            name="Get Me",
            venue="Hall",
            category="concert",
            event_datetime=starts_at,
            ticket_price=Decimal("10.00"),
            available_seats=5,
        )
    )


def test_get_event_returns_the_event(db_session):
    service = make_service(db_session)
    event = add(service, "SG-001", datetime.now(timezone.utc) + timedelta(days=5))

    found = service.get_event(event.id)

    assert found.id == event.id
    assert found.event_code == "SG-001"


def test_get_event_returns_past_events_too(db_session):
    service = make_service(db_session)
    event = add(service, "SG-PAST", datetime.now(timezone.utc) - timedelta(days=5))

    assert service.get_event(event.id).id == event.id


def test_get_missing_event_raises_not_found(db_session):
    service = make_service(db_session)

    with pytest.raises(EventNotFoundError):
        service.get_event(2_000_000_000)