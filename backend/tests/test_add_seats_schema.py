import pytest
from pydantic import ValidationError

from app.schemas.event import AddSeatsRequest


def test_accepts_valid_seat_count():
    assert AddSeatsRequest(seats=25).seats == 25


def test_accepts_minimum_and_maximum():
    assert AddSeatsRequest(seats=1).seats == 1
    assert AddSeatsRequest(seats=100_000).seats == 100_000


@pytest.mark.parametrize("value", [0, -1, 1.5, 100_001])
def test_rejects_invalid_seat_counts(value):
    with pytest.raises(ValidationError):
        AddSeatsRequest(seats=value)