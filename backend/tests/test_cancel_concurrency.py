import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import delete, select

from app.core.exceptions import BookingAlreadyCancelledError
from app.db.session import SessionLocal
from app.models.booking import Booking
from app.models.event import Event
from app.models.user import User
from app.repositories.booking_repository import BookingRepository
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.services.booking_service import BookingService

THREADS = 12


@pytest.fixture
def committed_booking(_create_tables):
    with SessionLocal() as session:
        user = UserRepository(session).create(
            name="Cancel Racer",
            email=f"cc-{uuid.uuid4().hex[:8]}@example.com",
            password_hash="not-a-real-hash",
        )
        event = EventRepository(session).create(
            event_code=f"CC-{uuid.uuid4().hex[:8].upper()}",
            name="Cancel Race",
            venue="Hall",
            category="concert",
            event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
            ticket_price=Decimal("100.00"),
            available_seats=10,
        )
        service = BookingService(BookingRepository(session), EventRepository(session))
        booking = service.book_tickets(user.id, event.id, 3)
        ids = {"user": user.id, "event": event.id, "booking": booking.id}
        session.commit()

    yield ids

    with SessionLocal() as session:
        session.execute(delete(Booking).where(Booking.event_id == ids["event"]))
        session.execute(delete(Event).where(Event.id == ids["event"]))
        session.execute(delete(User).where(User.id == ids["user"]))
        session.commit()


def attempt_cancel(user_id: int, booking_id: int, barrier) -> str:
    with SessionLocal() as session:
        service = BookingService(BookingRepository(session), EventRepository(session))
        barrier.wait()
        try:
            service.cancel_booking(user_id, booking_id)
            session.commit()
            return "cancelled"
        except BookingAlreadyCancelledError:
            session.rollback()
            return "already_cancelled"


def test_concurrent_cancels_restore_seats_exactly_once(committed_booking):
    barrier = threading.Barrier(THREADS)
    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        futures = [
            pool.submit(
                attempt_cancel, committed_booking["user"], committed_booking["booking"], barrier
            )
            for _ in range(THREADS)
        ]
        results = [f.result() for f in futures]

    with SessionLocal() as session:
        seats = session.scalar(
            select(Event.available_seats).where(Event.id == committed_booking["event"])
        )
        status = session.scalar(
            select(Booking.status).where(Booking.id == committed_booking["booking"])
        )

    assert results.count("cancelled") == 1
    assert results.count("already_cancelled") == THREADS - 1
    assert status == "cancelled"
    assert seats == 10