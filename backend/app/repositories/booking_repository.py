from decimal import Decimal

from sqlalchemy import select, update, func
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        user_id: int,
        event_id: int,
        tickets: int,
        unit_price_at_booking: Decimal,
        total_price: Decimal,
    ) -> Booking:
        booking = Booking(
            user_id=user_id,
            event_id=event_id,
            tickets=tickets,
            unit_price_at_booking=unit_price_at_booking,
            total_price=total_price,
        )
        self._session.add(booking)
        self._session.flush()
        return booking
    
    def list_for_user(self, user_id: int) -> list[Booking]:
        statement = (
            select(Booking)
            .where(Booking.user_id == user_id)
            .options(joinedload(Booking.event))
            .order_by(Booking.booking_datetime.desc(), Booking.id.desc())
        )
        return list(self._session.scalars(statement))
    
    def get_by_id(self, booking_id: int) -> Booking | None:
        statement = (
            select(Booking)
            .where(Booking.id == booking_id)
            .options(joinedload(Booking.event))
        )
        return self._session.scalar(statement)

    def mark_cancelled(self, booking_id: int) -> Booking | None:
        statement = (
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == "confirmed")
            .values(status="cancelled")
            .returning(Booking)
            .execution_options(populate_existing=True)
        )
        return self._session.scalars(statement).first()
    
    def count_for_event(self, event_id: int) -> int:
        statement = select(func.count()).select_from(Booking).where(
            Booking.event_id == event_id
        )
        return self._session.scalar(statement)