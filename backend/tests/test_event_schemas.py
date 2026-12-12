from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.event import EventCreate, EventResponse


def valid_payload(**overrides):
    payload = {
        "event_code": "CONCERT-001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "event_datetime": datetime.now(timezone.utc) + timedelta(days=30),
        "ticket_price": "499.50",
        "available_seats": 100,
    }
    payload.update(overrides)
    return payload


def test_event_create_accepts_valid_data():
    event = EventCreate(**valid_payload())

    assert event.event_code == "CONCERT-001"
    assert event.ticket_price == Decimal("499.50")
    assert event.available_seats == 100


def test_event_create_trims_whitespace():
    event = EventCreate(**valid_payload(name="  Rock Night  "))

    assert event.name == "Rock Night"


@pytest.mark.parametrize("field", ["event_code", "name", "venue", "category"])
def test_event_create_rejects_blank_text_fields(field):
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(**{field: "   "}))


def test_event_create_rejects_negative_price():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(ticket_price="-1"))


def test_event_create_rejects_more_than_two_decimal_places():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(ticket_price="10.999"))


def test_event_create_allows_zero_price():
    event = EventCreate(**valid_payload(ticket_price="0"))

    assert event.ticket_price == Decimal("0")


def test_event_create_rejects_negative_seats():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(available_seats=-1))


def test_event_create_allows_zero_seats():
    event = EventCreate(**valid_payload(available_seats=0))

    assert event.available_seats == 0


def test_event_create_rejects_non_integer_seats():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(available_seats=1.5))


def test_event_create_rejects_naive_datetime():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(event_datetime=datetime(2030, 1, 1, 18, 0)))


def test_event_create_rejects_too_long_event_code():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(event_code="X" * 51))


def test_event_response_fields():
    assert set(EventResponse.model_fields.keys()) == {
        "id",
        "event_code",
        "name",
        "venue",
        "category",
        "event_datetime",
        "ticket_price",
        "available_seats",
        "created_at",
        "updated_at",
    }