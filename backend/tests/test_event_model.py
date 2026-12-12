from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.event import Event


def make_event(**overrides) -> Event:
    values = {
        "event_code": "CONCERT-001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "event_datetime": datetime.now(timezone.utc) + timedelta(days=30),
        "ticket_price": Decimal("499.50"),
        "available_seats": 100,
    }
    values.update(overrides)
    return Event(**values)


def test_event_is_saved_and_reloaded(db_session):
    event = make_event()

    db_session.add(event)
    db_session.flush()
    db_session.expire_all()

    loaded = db_session.get(Event, event.id)
    assert loaded is not None
    assert loaded.event_code == "CONCERT-001"
    assert loaded.name == "Rock Night"
    assert loaded.venue == "City Arena"
    assert loaded.category == "concert"
    assert loaded.ticket_price == Decimal("499.50")
    assert loaded.available_seats == 100
    assert loaded.event_datetime.tzinfo is not None
    assert loaded.created_at is not None
    assert loaded.updated_at is not None


def test_duplicate_event_code_is_rejected_by_database(db_session):
    db_session.add(make_event(event_code="SAME-001"))
    db_session.flush()

    db_session.add(make_event(event_code="SAME-001", name="Another Event"))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_negative_available_seats_is_rejected_by_database(db_session):
    db_session.add(make_event(available_seats=-1))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_zero_available_seats_is_allowed(db_session):
    db_session.add(make_event(available_seats=0))

    db_session.flush()


def test_negative_ticket_price_is_rejected_by_database(db_session):
    db_session.add(make_event(ticket_price=Decimal("-1.00")))

    with pytest.raises(IntegrityError):
        db_session.flush()