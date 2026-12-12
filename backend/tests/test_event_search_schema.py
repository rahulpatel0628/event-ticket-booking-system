from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas.event import EventSearchFilters

START = datetime(2030, 1, 1, 12, 0, tzinfo=timezone.utc)


def test_no_filters_is_valid():
    filters = EventSearchFilters()

    assert filters.name is None
    assert filters.venue is None
    assert filters.category is None
    assert filters.date_from is None
    assert filters.date_to is None
    assert filters.min_price is None
    assert filters.max_price is None


def test_accepts_all_filters_together():
    filters = EventSearchFilters(
        name="rock",
        venue="arena",
        category="concert",
        date_from=START,
        date_to=START + timedelta(days=7),
        min_price="100",
        max_price="500.50",
    )

    assert filters.category == "concert"
    assert filters.min_price == Decimal("100")
    assert filters.max_price == Decimal("500.50")


def test_text_filters_are_trimmed():
    filters = EventSearchFilters(name="  rock  ")

    assert filters.name == "rock"


@pytest.mark.parametrize("field", ["name", "venue", "category"])
def test_blank_text_filters_are_rejected(field):
    with pytest.raises(ValidationError):
        EventSearchFilters(**{field: "   "})


def test_negative_min_price_is_rejected():
    with pytest.raises(ValidationError):
        EventSearchFilters(min_price="-1")


def test_negative_max_price_is_rejected():
    with pytest.raises(ValidationError):
        EventSearchFilters(max_price="-1")


def test_date_from_after_date_to_is_rejected():
    with pytest.raises(ValidationError):
        EventSearchFilters(date_from=START + timedelta(days=1), date_to=START)


def test_equal_date_bounds_are_allowed():
    filters = EventSearchFilters(date_from=START, date_to=START)

    assert filters.date_from == filters.date_to


def test_min_price_above_max_price_is_rejected():
    with pytest.raises(ValidationError):
        EventSearchFilters(min_price="500", max_price="100")


def test_equal_price_bounds_are_allowed():
    filters = EventSearchFilters(min_price="100", max_price="100")

    assert filters.min_price == filters.max_price


def test_naive_date_bound_is_rejected():
    with pytest.raises(ValidationError):
        EventSearchFilters(date_from=datetime(2030, 1, 1, 12, 0))


def test_open_ended_ranges_are_allowed():
    only_from = EventSearchFilters(date_from=START)
    only_max = EventSearchFilters(max_price="200")

    assert only_from.date_to is None
    assert only_max.min_price is None