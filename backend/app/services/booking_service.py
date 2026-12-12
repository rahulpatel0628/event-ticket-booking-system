from datetime import datetime, timezone
from decimal import Decimal

from app.core.exceptions import (
    EventAlreadyStartedError,
    EventNotFoundError,
    InsufficientSeatsError,
    InvalidTicketCountError,
)
from app.models.booking import Booking
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository

CENTS = Decimal("0.01")


class BookingService:
    def __init__(
        self, booking_repository: BookingRepository, event_repository: EventRepository
    ) -> None:
        self._bookings = booking_repository
        self._events = event_repository

    def book_tickets(
        self,
        user_id: int,
        event_id: int,
        tickets: int,
        now: datetime | None = None,
    ) -> Booking:
        if isinstance(tickets, bool) or not isinstance(tickets, int) or tickets < 1:
            raise InvalidTicketCountError(tickets)

        if now is None:
            now = datetime.now(timezone.utc)

        event = self._events.get_by_id(event_id)
        if event is None:
            raise EventNotFoundError(event_id)
        if event.event_datetime <= now:
            raise EventAlreadyStartedError(event_id)

        reserved = self._events.reserve_seats(event_id, tickets)
        if reserved is None:
            raise InsufficientSeatsError(event_id)

        unit_price = reserved.ticket_price
        return self._bookings.create(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            unit_price_at_booking=unit_price,
            total_price=(unit_price * tickets).quantize(CENTS),
        )
    
    def list_my_bookings(self, user_id: int) -> list[Booking]:
        return self._bookings.list_for_user(user_id)