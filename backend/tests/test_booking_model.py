import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User


def make_user(session) -> User:
    user = User(
        name="Rahul Patel",
        email=f"user-{uuid.uuid4().hex[:8]}@example.com",
        password_hash="not-a-real-hash",
    )
    session.add(user)
    session.flush()
    return user


def make_event(session) -> Event:
    event = Event(
        event_code=f"BK-{uuid.uuid4().hex[:8].upper()}",
        name="Rock Night",
        venue="City Arena",
        category="concert",
        event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
        ticket_price=Decimal("499.50"),
        available_seats=100,
    )
    session.add(event)
    session.flush()
    return event


def make_booking(user, event, **overrides) -> Booking:
    values = {
        "user_id": user.id,
        "event_id": event.id,
        "tickets": 2,
        "unit_price_at_booking": Decimal("499.50"),
        "total_price": Decimal("999.00"),
    }
    values.update(overrides)
    return Booking(**values)


def test_booking_is_saved_with_defaults(db_session):
    user = make_user(db_session)
    event = make_event(db_session)
    booking = make_booking(user, event)

    db_session.add(booking)
    db_session.flush()
    db_session.expire_all()

    loaded = db_session.get(Booking, booking.id)
    assert loaded is not None
    assert loaded.user_id == user.id
    assert loaded.event_id == event.id
    assert loaded.tickets == 2
    assert loaded.unit_price_at_booking == Decimal("499.50")
    assert loaded.total_price == Decimal("999.00")
    assert loaded.status == "confirmed"
    assert loaded.booking_datetime is not None
    assert loaded.booking_datetime.tzinfo is not None


def test_cancelled_status_is_allowed(db_session):
    user = make_user(db_session)
    event = make_event(db_session)

    db_session.add(make_booking(user, event, status="cancelled"))

    db_session.flush()


@pytest.mark.parametrize("tickets", [0, -1])
def test_tickets_below_one_are_rejected_by_database(db_session, tickets):
    user = make_user(db_session)
    event = make_event(db_session)

    db_session.add(make_booking(user, event, tickets=tickets))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_invalid_status_is_rejected_by_database(db_session):
    user = make_user(db_session)
    event = make_event(db_session)

    db_session.add(make_booking(user, event, status="pending"))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_negative_total_price_is_rejected_by_database(db_session):
    user = make_user(db_session)
    event = make_event(db_session)

    db_session.add(make_booking(user, event, total_price=Decimal("-1.00")))

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_booking_for_missing_user_is_rejected(db_session):
    event = make_event(db_session)

    db_session.add(
        Booking(
            user_id=2_000_000_000,
            event_id=event.id,
            tickets=1,
            unit_price_at_booking=Decimal("10.00"),
            total_price=Decimal("10.00"),
        )
    )

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_booking_for_missing_event_is_rejected(db_session):
    user = make_user(db_session)

    db_session.add(
        Booking(
            user_id=user.id,
            event_id=2_000_000_000,
            tickets=1,
            unit_price_at_booking=Decimal("10.00"),
            total_price=Decimal("10.00"),
        )
    )

    with pytest.raises(IntegrityError):
        db_session.flush()


def test_event_with_bookings_cannot_be_deleted(db_session):
    user = make_user(db_session)
    event = make_event(db_session)
    db_session.add(make_booking(user, event))
    db_session.flush()

    db_session.delete(event)

    with pytest.raises(IntegrityError):
        db_session.flush()