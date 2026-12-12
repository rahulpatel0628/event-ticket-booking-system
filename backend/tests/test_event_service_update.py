from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.core.exceptions import EventCodeAlreadyExistsError, EventNotFoundError
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventUpdate
from app.services.event_service import EventService


from app.repositories.booking_repository import BookingRepository

def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def add(service: EventService, code: str, seats: int = 40):
    return service.create_event(
        EventCreate(
            event_code=code,
            name="Original",
            venue="Old Venue",
            category="concert",
            event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
            ticket_price=Decimal("100.00"),
            available_seats=seats,
        )
    )


def make_update(code: str, **overrides) -> EventUpdate:
    values = {
        "event_code": code,
        "name": "Renamed",
        "venue": "New Venue",
        "category": "theatre",
        "event_datetime": datetime.now(timezone.utc) + timedelta(days=60),
        "ticket_price": Decimal("250.00"),
    }
    values.update(overrides)
    return EventUpdate(**values)


def test_update_event_changes_fields(db_session):
    service = make_service(db_session)
    event = add(service, "SU-001")

    updated = service.update_event(event.id, make_update("SU-001"))

    assert updated.id == event.id
    assert updated.name == "Renamed"
    assert updated.venue == "New Venue"
    assert updated.category == "theatre"
    assert updated.ticket_price == Decimal("250.00")


def test_update_event_can_change_to_an_unused_code(db_session):
    service = make_service(db_session)
    event = add(service, "SU-OLD")

    updated = service.update_event(event.id, make_update("SU-NEW"))

    assert updated.event_code == "SU-NEW"


def test_update_event_may_keep_its_own_code(db_session):
    service = make_service(db_session)
    event = add(service, "SU-SAME")

    updated = service.update_event(event.id, make_update("SU-SAME"))

    assert updated.event_code == "SU-SAME"


def test_update_event_rejects_code_used_by_another_event(db_session):
    service = make_service(db_session)
    add(service, "SU-TAKEN")
    event = add(service, "SU-MINE")

    with pytest.raises(EventCodeAlreadyExistsError):
        service.update_event(event.id, make_update("SU-TAKEN"))


def test_update_event_does_not_change_available_seats(db_session):
    service = make_service(db_session)
    event = add(service, "SU-SEATS", seats=40)

    updated = service.update_event(event.id, make_update("SU-SEATS"))

    assert updated.available_seats == 40


def test_update_missing_event_raises_not_found(db_session):
    service = make_service(db_session)

    with pytest.raises(EventNotFoundError):
        service.update_event(2_000_000_000, make_update("SU-GHOST"))