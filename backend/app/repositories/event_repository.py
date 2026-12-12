from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventSearchFilters


def _escape_like(term: str) -> str:
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class EventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        event_code: str,
        name: str,
        venue: str,
        category: str,
        event_datetime: datetime,
        ticket_price: Decimal,
        available_seats: int,
    ) -> Event:
        event = Event(
            event_code=event_code,
            name=name,
            venue=venue,
            category=category,
            event_datetime=event_datetime,
            ticket_price=ticket_price,
            available_seats=available_seats,
        )
        self._session.add(event)
        self._session.flush()
        return event

    def get_by_id(self, event_id: int) -> Event | None:
        return self._session.get(Event, event_id)

    def get_by_code(self, event_code: str) -> Event | None:
        statement = select(Event).where(Event.event_code == event_code)
        return self._session.scalar(statement)

    def list_upcoming(self, now: datetime) -> list[Event]:
        statement = (
            select(Event)
            .where(Event.event_datetime > now)
            .order_by(Event.event_datetime)
        )
        return list(self._session.scalars(statement))

    def search(self, filters: EventSearchFilters, now: datetime) -> list[Event]:
        statement = select(Event).where(Event.event_datetime > now)

        if filters.name is not None:
            pattern = f"%{_escape_like(filters.name)}%"
            statement = statement.where(Event.name.ilike(pattern, escape="\\"))
        if filters.venue is not None:
            pattern = f"%{_escape_like(filters.venue)}%"
            statement = statement.where(Event.venue.ilike(pattern, escape="\\"))
        if filters.category is not None:
            statement = statement.where(
                func.lower(Event.category) == filters.category.lower()
            )
        if filters.date_from is not None:
            statement = statement.where(Event.event_datetime >= filters.date_from)
        if filters.date_to is not None:
            statement = statement.where(Event.event_datetime <= filters.date_to)
        if filters.min_price is not None:
            statement = statement.where(Event.ticket_price >= filters.min_price)
        if filters.max_price is not None:
            statement = statement.where(Event.ticket_price <= filters.max_price)

        statement = statement.order_by(Event.event_datetime)
        return list(self._session.scalars(statement))
    
    def save(self, event: Event) -> Event:
        self._session.flush()
        return event
    
    def delete(self, event: Event) -> None:
        self._session.delete(event)
        self._session.flush()
    
    def add_seats(self, event_id: int, count: int) -> Event | None:
        statement = (
            update(Event)
            .where(Event.id == event_id)
            .values(available_seats=Event.available_seats + count)
            .returning(Event)
            .execution_options(populate_existing=True)
        )
        return self._session.scalars(statement).first()
        
    def reserve_seats(self, event_id: int, count: int) -> Event | None:
        statement = (
            update(Event)
            .where(Event.id == event_id, Event.available_seats >= count)
            .values(available_seats=Event.available_seats - count)
            .returning(Event)
            .execution_options(populate_existing=True)
        )
        return self._session.scalars(statement).first()