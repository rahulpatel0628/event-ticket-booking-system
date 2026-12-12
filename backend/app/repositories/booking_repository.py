from decimal import Decimal

from sqlalchemy.orm import Session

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