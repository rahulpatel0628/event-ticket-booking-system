from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.repositories.event_repository import EventRepository

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


def add_event(repository: EventRepository, code: str, starts_at: datetime):
    return repository.create(
        event_code=code,
        name=f"Event {code}",
        venue="City Arena",
        category="concert",
        event_datetime=starts_at,
        ticket_price=Decimal("499.50"),
        available_seats=100,
    )


def test_create_persists_event_and_assigns_id(db_session):
    repository = EventRepository(db_session)

    event = add_event(repository, "CREATE-001", NOW + timedelta(days=1))

    assert event.id is not None
    assert event.event_code == "CREATE-001"
    assert event.ticket_price == Decimal("499.50")
    assert event.available_seats == 100


def test_get_by_id_returns_existing_event(db_session):
    repository = EventRepository(db_session)
    created = add_event(repository, "BYID-001", NOW + timedelta(days=1))

    found = repository.get_by_id(created.id)

    assert found is not None
    assert found.event_code == "BYID-001"


def test_get_by_id_returns_none_when_missing(db_session):
    repository = EventRepository(db_session)

    assert repository.get_by_id(2_000_000_000) is None


def test_get_by_code_returns_existing_event(db_session):
    repository = EventRepository(db_session)
    created = add_event(repository, "BYCODE-001", NOW + timedelta(days=1))

    found = repository.get_by_code("BYCODE-001")

    assert found is not None
    assert found.id == created.id


def test_get_by_code_returns_none_when_missing(db_session):
    repository = EventRepository(db_session)

    assert repository.get_by_code("NO-SUCH-CODE") is None


def test_list_upcoming_excludes_past_and_already_started_events(db_session):
    repository = EventRepository(db_session)
    add_event(repository, "UP-PAST", NOW - timedelta(days=1))
    add_event(repository, "UP-STARTING-NOW", NOW)
    add_event(repository, "UP-FUTURE", NOW + timedelta(seconds=1))

    codes = {e.event_code for e in repository.list_upcoming(NOW)}

    assert "UP-FUTURE" in codes
    assert "UP-PAST" not in codes
    assert "UP-STARTING-NOW" not in codes


def test_list_upcoming_orders_soonest_first(db_session):
    repository = EventRepository(db_session)
    add_event(repository, "ORD-C", NOW + timedelta(days=3))
    add_event(repository, "ORD-A", NOW + timedelta(days=1))
    add_event(repository, "ORD-B", NOW + timedelta(days=2))

    ordered = [
        e.event_code
        for e in repository.list_upcoming(NOW)
        if e.event_code.startswith("ORD-")
    ]

    assert ordered == ["ORD-A", "ORD-B", "ORD-C"]