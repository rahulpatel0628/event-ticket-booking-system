from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventSearchFilters
from app.services.event_service import EventService

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


from app.repositories.booking_repository import BookingRepository

def make_service(db_session) -> EventService:
    return EventService(EventRepository(db_session), BookingRepository(db_session))


def add(service: EventService, code: str, starts_at: datetime, name: str):
    return service.create_event(
        EventCreate(
            event_code=code,
            name=name,
            venue="City Arena",
            category="concert",
            event_datetime=starts_at,
            ticket_price=Decimal("10.00"),
            available_seats=10,
        )
    )


def test_search_events_applies_filters_and_given_clock(db_session):
    service = make_service(db_session)
    add(service, "SS-HIT", NOW + timedelta(days=1), "Svc Search Rock")
    add(service, "SS-NAME-MISS", NOW + timedelta(days=1), "Svc Search Jazz")
    add(service, "SS-PAST", NOW - timedelta(days=1), "Svc Search Rock Past")

    result = service.search_events(EventSearchFilters(name="svc search rock"), now=NOW)

    assert [e.event_code for e in result] == ["SS-HIT"]


def test_search_events_defaults_to_real_clock(db_session):
    service = make_service(db_session)
    real_now = datetime.now(timezone.utc)
    add(service, "SSR-FUTURE", real_now + timedelta(days=1), "Svc Real Clock Show")
    add(service, "SSR-PAST", real_now - timedelta(days=1), "Svc Real Clock Show")

    result = service.search_events(EventSearchFilters(name="svc real clock show"))

    assert [e.event_code for e in result] == ["SSR-FUTURE"]