import pytest
from pydantic import ValidationError

from app.schemas.booking import BookRequest


def test_accepts_valid_ticket_count():
    assert BookRequest(tickets=2).tickets == 2


def test_accepts_minimum_and_maximum():
    assert BookRequest(tickets=1).tickets == 1
    assert BookRequest(tickets=10).tickets == 10


@pytest.mark.parametrize("value", [0, -1, 1.5, 11, "abc"])
def test_rejects_invalid_ticket_counts(value):
    with pytest.raises(ValidationError):
        BookRequest(tickets=value)


def test_missing_tickets_is_rejected():
    with pytest.raises(ValidationError):
        BookRequest()