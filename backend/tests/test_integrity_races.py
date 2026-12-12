import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.core.exceptions import EmailAlreadyRegisteredError, EventCodeAlreadyExistsError
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.schemas.event import EventCreate, EventUpdate
from app.services.auth_service import AuthService
from app.services.event_service import EventService


def event_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def event_data(code: str) -> EventCreate:
    return EventCreate(
        event_code=code,
        name="Race Show",
        venue="Hall",
        category="concert",
        event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("10.00"),
        available_seats=10,
    )


def test_register_race_on_email_becomes_domain_error(db_session, monkeypatch):
    service = AuthService(UserRepository(db_session))
    email = f"race-{uuid.uuid4().hex[:8]}@example.com"
    service.register("First", email, "StrongPass123")
    monkeypatch.setattr(UserRepository, "get_by_email", lambda self, e: None)

    with pytest.raises(EmailAlreadyRegisteredError):
        service.register("Second", email, "StrongPass123")


def test_create_event_race_on_code_becomes_domain_error(db_session, monkeypatch):
    service = event_service(db_session)
    code = f"RACE-{uuid.uuid4().hex[:8].upper()}"
    service.create_event(event_data(code))
    monkeypatch.setattr(EventRepository, "get_by_code", lambda self, c: None)

    with pytest.raises(EventCodeAlreadyExistsError):
        service.create_event(event_data(code))


def test_update_event_race_on_code_becomes_domain_error(db_session, monkeypatch):
    service = event_service(db_session)
    taken = f"RACE-{uuid.uuid4().hex[:8].upper()}"
    mine = f"RACE-{uuid.uuid4().hex[:8].upper()}"
    service.create_event(event_data(taken))
    event = service.create_event(event_data(mine))
    monkeypatch.setattr(EventRepository, "get_by_code", lambda self, c: None)
    update = EventUpdate(
        event_code=taken,
        name="Race Show",
        venue="Hall",
        category="concert",
        event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("10.00"),
    )

    with pytest.raises(EventCodeAlreadyExistsError):
        service.update_event(event.id, update)