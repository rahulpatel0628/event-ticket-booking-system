from datetime import datetime, timezone

from app.core.exceptions import EventCodeAlreadyExistsError
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventSearchFilters

from app.core.exceptions import EventCodeAlreadyExistsError, EventNotFoundError
from app.schemas.event import EventCreate, EventSearchFilters, EventUpdate

from app.core.exceptions import EventHasBookingsError
from app.repositories.booking_repository import BookingRepository

from sqlalchemy.exc import IntegrityError

def _is_code_conflict(exc: IntegrityError) -> bool:
    return "event_code" in str(exc.orig)


class EventService:
    def __init__(
        self,
        event_repository: EventRepository,
        booking_repository: BookingRepository,
    ) -> None:
        self._events = event_repository
        self._bookings = booking_repository

    def create_event(self, data: EventCreate) -> Event:
        if self._events.get_by_code(data.event_code) is not None:
            raise EventCodeAlreadyExistsError(data.event_code)

        try:
            return self._events.create(
                event_code=data.event_code,
                name=data.name,
                venue=data.venue,
                category=data.category,
                event_datetime=data.event_datetime,
                ticket_price=data.ticket_price,
                available_seats=data.available_seats,
            )
        except IntegrityError as exc:
            if _is_code_conflict(exc):
                raise EventCodeAlreadyExistsError(data.event_code) from exc
            raise

    def list_upcoming_events(self, now: datetime | None = None) -> list[Event]:
        if now is None:
            now = datetime.now(timezone.utc)
        return self._events.list_upcoming(now)

    def search_events(
        self, filters: EventSearchFilters, now: datetime | None = None
    ) -> list[Event]:
        if now is None:
            now = datetime.now(timezone.utc)
        return self._events.search(filters, now)
    
    def update_event(self, event_id: int, data: EventUpdate) -> Event:
        event = self._events.get_by_id(event_id)
        if event is None:
            raise EventNotFoundError(event_id)

        existing = self._events.get_by_code(data.event_code)
        if existing is not None and existing.id != event.id:
            raise EventCodeAlreadyExistsError(data.event_code)

        event.event_code = data.event_code
        event.name = data.name
        event.venue = data.venue
        event.category = data.category
        event.event_datetime = data.event_datetime
        event.ticket_price = data.ticket_price
        try:
            self._events.save(event)
        except IntegrityError as exc:
            if _is_code_conflict(exc):
                raise EventCodeAlreadyExistsError(data.event_code) from exc
            raise
        
        return event
    
    def delete_event(self, event_id: int) -> None:
        event = self._events.get_by_id(event_id)
        if event is None:
            raise EventNotFoundError(event_id)
        if self._bookings.count_for_event(event_id) > 0:
            raise EventHasBookingsError(event_id)

        self._events.delete(event)
    
    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self._events.add_seats(event_id, seats)
        if event is None:
            raise EventNotFoundError(event_id)
        return event
        
    def get_event(self, event_id: int) -> Event:
        event = self._events.get_by_id(event_id)
        if event is None:
            raise EventNotFoundError(event_id)
        return event