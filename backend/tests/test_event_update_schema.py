from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.event import EventUpdate


def valid_payload(**overrides):
    payload = {
        "event_code": "UPD-001",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "event_datetime": datetime.now(timezone.utc) + timedelta(days=30),
        "ticket_price": "499.50",
    }
    payload.update(overrides)
    return payload


def test_event_update_accepts_valid_data():
    update = EventUpdate(**valid_payload())

    assert update.event_code == "UPD-001"
    assert update.ticket_price == Decimal("499.50")


def test_event_update_has_exactly_the_editable_fields():
    assert set(EventUpdate.model_fields.keys()) == {
        "event_code",
        "name",
        "venue",
        "category",
        "event_datetime",
        "ticket_price",
    }


def test_event_update_ignores_client_supplied_seats():
    update = EventUpdate(**valid_payload(available_seats=999))

    assert not hasattr(update, "available_seats")


@pytest.mark.parametrize("field", ["event_code", "name", "venue", "category"])
def test_event_update_rejects_blank_text_fields(field):
    with pytest.raises(ValidationError):
        EventUpdate(**valid_payload(**{field: "   "}))


def test_event_update_rejects_negative_price():
    with pytest.raises(ValidationError):
        EventUpdate(**valid_payload(ticket_price="-1"))


def test_event_update_rejects_naive_datetime():
    with pytest.raises(ValidationError):
        EventUpdate(**valid_payload(event_datetime=datetime(2030, 1, 1, 18, 0)))