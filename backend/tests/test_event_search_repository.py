from datetime import datetime, timedelta, timezone
from decimal import Decimal

from app.repositories.event_repository import EventRepository
from app.schemas.event import EventSearchFilters

NOW = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


def add(repository, code, *, name="Plain", venue="Hall", category="concert",
        days=10, price="100.00"):
    return repository.create(
        event_code=code,
        name=name,
        venue=venue,
        category=category,
        event_datetime=NOW + timedelta(days=days),
        ticket_price=Decimal(price),
        available_seats=10,
    )


def codes(repository, filters, prefix):
    return [
        e.event_code
        for e in repository.search(filters, NOW)
        if e.event_code.startswith(prefix)
    ]


def test_no_filters_returns_all_upcoming_soonest_first(db_session):
    repo = EventRepository(db_session)
    add(repo, "S0-B", days=20)
    add(repo, "S0-A", days=10)
    add(repo, "S0-PAST", days=-5)

    assert codes(repo, EventSearchFilters(), "S0-") == ["S0-A", "S0-B"]


def test_name_filter_is_partial_and_case_insensitive(db_session):
    repo = EventRepository(db_session)
    add(repo, "S1-HIT", name="Grand ROCK Night")
    add(repo, "S1-MISS", name="Jazz Evening")

    assert codes(repo, EventSearchFilters(name="rock"), "S1-") == ["S1-HIT"]


def test_venue_filter_is_partial_and_case_insensitive(db_session):
    repo = EventRepository(db_session)
    add(repo, "S2-HIT", venue="City Arena")
    add(repo, "S2-MISS", venue="Town Hall")

    assert codes(repo, EventSearchFilters(venue="arena"), "S2-") == ["S2-HIT"]


def test_category_filter_is_exact_and_case_insensitive(db_session):
    repo = EventRepository(db_session)
    add(repo, "S3-HIT", category="Concert")
    add(repo, "S3-PARTIAL", category="concertina")
    add(repo, "S3-MISS", category="sports")

    assert codes(repo, EventSearchFilters(category="concert"), "S3-") == ["S3-HIT"]


def test_date_range_is_inclusive(db_session):
    repo = EventRepository(db_session)
    add(repo, "S4-BEFORE", days=9)
    add(repo, "S4-START", days=10)
    add(repo, "S4-END", days=12)
    add(repo, "S4-AFTER", days=13)

    filters = EventSearchFilters(
        date_from=NOW + timedelta(days=10), date_to=NOW + timedelta(days=12)
    )

    assert codes(repo, filters, "S4-") == ["S4-START", "S4-END"]


def test_price_range_is_inclusive(db_session):
    repo = EventRepository(db_session)
    add(repo, "S5-LOW", price="99.99", days=1)
    add(repo, "S5-MIN", price="100.00", days=2)
    add(repo, "S5-MAX", price="200.00", days=3)
    add(repo, "S5-HIGH", price="200.01", days=4)

    filters = EventSearchFilters(min_price="100", max_price="200")

    assert codes(repo, filters, "S5-") == ["S5-MIN", "S5-MAX"]


def test_filters_combine_with_and(db_session):
    repo = EventRepository(db_session)
    add(repo, "S6-HIT", name="Rock Night", category="concert", price="150.00")
    add(repo, "S6-WRONG-CAT", name="Rock Night", category="sports", price="150.00")
    add(repo, "S6-WRONG-PRICE", name="Rock Night", category="concert", price="900.00")

    filters = EventSearchFilters(name="rock", category="concert", max_price="200")

    assert codes(repo, filters, "S6-") == ["S6-HIT"]


def test_search_excludes_past_and_already_started_events(db_session):
    repo = EventRepository(db_session)
    add(repo, "S7-PAST", days=-1)
    add(repo, "S7-NOW", days=0)
    add(repo, "S7-FUTURE", days=1)

    assert codes(repo, EventSearchFilters(), "S7-") == ["S7-FUTURE"]


def test_search_with_no_matches_returns_empty_list(db_session):
    repo = EventRepository(db_session)
    add(repo, "S8-ONLY", name="Rock Night")

    result = repo.search(EventSearchFilters(name="zzz-no-such-event-zzz"), NOW)

    assert result == []


def test_like_wildcards_in_input_are_treated_literally(db_session):
    repo = EventRepository(db_session)
    add(repo, "S9-LITERAL", name="50% Off Night")
    add(repo, "S9-OTHER", name="Totally Different")

    percent = codes(repo, EventSearchFilters(name="50%"), "S9-")
    underscore = codes(repo, EventSearchFilters(name="_"), "S9-")

    assert percent == ["S9-LITERAL"]
    assert underscore == []