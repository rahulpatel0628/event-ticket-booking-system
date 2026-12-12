from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import Event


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