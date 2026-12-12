from datetime import datetime, timezone

from app.core.exceptions import EventCodeAlreadyExistsError
from app.models.event import Event
from app.repositories.event_repository import EventRepository
from app.schemas.event import EventCreate, EventSearchFilters


class EventService:
    def __init__(self, event_repository: EventRepository) -> None:
        self._events = event_repository

    def create_event(self, data: EventCreate) -> Event:
        if self._events.get_by_code(data.event_code) is not None:
            raise EventCodeAlreadyExistsError(data.event_code)

        return self._events.create(
            event_code=data.event_code,
            name=data.name,
            venue=data.venue,
            category=data.category,
            event_datetime=data.event_datetime,
            ticket_price=data.ticket_price,
            available_seats=data.available_seats,
        )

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