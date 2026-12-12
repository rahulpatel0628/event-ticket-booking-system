import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.services.booking_service import BookingService

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


def make_service(db_session) -> BookingService:
    return BookingService(BookingRepository(db_session), EventRepository(db_session))


def make_user(db_session):
    return UserRepository(db_session).create(
        name="Rahul Patel",
        email=f"user-{uuid.uuid4().hex[:8]}@example.com",
        password_hash="not-a-real-hash",
    )


def make_event(db_session, name="Rock Night"):
    return EventRepository(db_session).create(
        event_code=f"BL-{uuid.uuid4().hex[:8].upper()}",
        name=name,
        venue="City Arena",
        category="concert",
        event_datetime=NOW + timedelta(days=30),
        ticket_price=Decimal("100.00"),
        available_seats=50,
    )


def test_list_returns_only_the_users_own_bookings(db_session):
    service = make_service(db_session)
    me = make_user(db_session)
    other = make_user(db_session)
    event = make_event(db_session)
    mine = service.book_tickets(me.id, event.id, 1, now=NOW)
    service.book_tickets(other.id, event.id, 2, now=NOW)

    result = service.list_my_bookings(me.id)

    assert [b.id for b in result] == [mine.id]


def test_list_is_newest_first(db_session):
    service = make_service(db_session)
    me = make_user(db_session)
    event = make_event(db_session)
    first = service.book_tickets(me.id, event.id, 1, now=NOW)
    second = service.book_tickets(me.id, event.id, 1, now=NOW)

    result = service.list_my_bookings(me.id)

    assert [b.id for b in result] == [second.id, first.id]


def test_list_is_empty_when_user_has_no_bookings(db_session):
    service = make_service(db_session)
    me = make_user(db_session)

    assert service.list_my_bookings(me.id) == []


def test_listed_booking_exposes_its_event(db_session):
    service = make_service(db_session)
    me = make_user(db_session)
    event = make_event(db_session, name="Jazz Evening")
    service.book_tickets(me.id, event.id, 1, now=NOW)

    result = service.list_my_bookings(me.id)

    assert result[0].event.name == "Jazz Evening"
    assert result[0].event.event_datetime == event.event_datetime