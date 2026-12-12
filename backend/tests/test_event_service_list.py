from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate
from app.services.event_service import EventService

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


from app.repositories.booking_repository import BookingRepository

def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def add(service: EventService, code: str, starts_at: datetime):
    return service.create_event(
        EventCreate(
            event_code=code,
            name=f"Event {code}",
            venue="City Arena",
            category="concert",
            event_datetime=starts_at,
            ticket_price=Decimal("10.00"),
            available_seats=10,
        )
    )


def test_list_upcoming_events_uses_given_clock(db_session):
    service = make_service(db_session)
    add(service, "SL-PAST", NOW - timedelta(days=1))
    add(service, "SL-FUTURE", NOW + timedelta(days=1))

    codes = {e.event_code for e in service.list_upcoming_events(now=NOW)}

    assert "SL-FUTURE" in codes
    assert "SL-PAST" not in codes


def test_list_upcoming_events_defaults_to_real_clock(db_session):
    service = make_service(db_session)
    real_now = datetime.now(timezone.utc)
    add(service, "SLR-PAST", real_now - timedelta(days=1))
    add(service, "SLR-FUTURE", real_now + timedelta(days=1))

    codes = {e.event_code for e in service.list_upcoming_events()}

    assert "SLR-FUTURE" in codes
    assert "SLR-PAST" not in codes