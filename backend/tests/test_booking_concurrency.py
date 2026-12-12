import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import delete, func, select

from app.core.exceptions import InsufficientSeatsError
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
def committed_event(_create_tables):
    created = {"event_ids": [], "user_ids": []}

    def _make(seats: int) -> tuple[int, int]:
        with SessionLocal() as session:
            user = UserRepository(session).create(
                name="Concurrent User",
                email=f"conc-{uuid.uuid4().hex[:8]}@example.com",
                password_hash="not-a-real-hash",
            )
            event = EventRepository(session).create(
                event_code=f"CONC-{uuid.uuid4().hex[:8].upper()}",
                name="Concurrency Show",
                venue="Hall",
                category="concert",
                event_datetime=datetime.now(timezone.utc) + timedelta(days=30),
                ticket_price=Decimal("100.00"),
                available_seats=seats,
            )
            session.commit()
            created["event_ids"].append(event.id)
            created["user_ids"].append(user.id)
            return user.id, event.id

    yield _make

    with SessionLocal() as session:
        session.execute(delete(Booking).where(Booking.event_id.in_(created["event_ids"])))
        session.execute(delete(Event).where(Event.id.in_(created["event_ids"])))
        session.execute(delete(User).where(User.id.in_(created["user_ids"])))
        session.commit()


def attempt_booking(user_id: int, event_id: int, tickets: int, barrier) -> str:
    with SessionLocal() as session:
        service = BookingService(BookingRepository(session), EventRepository(session))
        barrier.wait()
        try:
            service.book_tickets(user_id, event_id, tickets)
            session.commit()
            return "booked"
        except InsufficientSeatsError:
            session.rollback()
            return "sold_out"


def race(user_id: int, event_id: int, tickets: int) -> list[str]:
    barrier = threading.Barrier(THREADS)
    with ThreadPoolExecutor(max_workers=THREADS) as pool:
        futures = [
            pool.submit(attempt_booking, user_id, event_id, tickets, barrier)
            for _ in range(THREADS)
        ]
        return [f.result() for f in futures]


def final_state(event_id: int) -> tuple[int, int, int]:
    with SessionLocal() as session:
        seats = session.scalar(select(Event.available_seats).where(Event.id == event_id))
        count = session.scalar(
            select(func.count()).select_from(Booking).where(Booking.event_id == event_id)
        )
        sold = session.scalar(
            select(func.coalesce(func.sum(Booking.tickets), 0)).where(
                Booking.event_id == event_id
            )
        )
        return seats, count, sold


def test_concurrent_single_ticket_bookings_never_oversell(committed_event):
    user_id, event_id = committed_event(seats=5)

    results = race(user_id, event_id, tickets=1)

    seats, booking_count, tickets_sold = final_state(event_id)
    assert results.count("booked") == 5
    assert results.count("sold_out") == THREADS - 5
    assert seats == 0
    assert booking_count == 5
    assert tickets_sold == 5


def test_concurrent_multi_ticket_bookings_never_oversell(committed_event):
    user_id, event_id = committed_event(seats=10)

    results = race(user_id, event_id, tickets=3)

    seats, booking_count, tickets_sold = final_state(event_id)
    assert results.count("booked") == 3
    assert seats == 1
    assert booking_count == 3
    assert tickets_sold == 9