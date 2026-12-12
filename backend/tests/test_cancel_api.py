from datetime import datetime, timedelta, timezone


def create_event(client, headers, code, seats=10) -> int:
    payload = {
        "event_code": code,
        "name": "Cancel Show",
        "venue": "Hall",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "100.00",
        "available_seats": seats,
    }
    response = client.post("/api/events", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def book(client, headers, event_id, tickets) -> int:
    response = client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers
    )
    assert response.status_code == 201
    return response.json()["id"]


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def seats_of(client, headers, event_id) -> int:
    events = client.get("/api/events", headers=headers).json()
    return next(e["available_seats"] for e in events if e["id"] == event_id)


def status_of(client, headers, booking_id) -> str:
    bookings = client.get("/api/bookings/me", headers=headers).json()
    return next(b["status"] for b in bookings if b["id"] == booking_id)


def test_owner_can_cancel_and_seats_are_restored(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=10)
    user_headers = auth_headers(unique_email)
    booking_id = book(client, user_headers, event_id, 4)
    assert seats_of(client, user_headers, event_id) == 6

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == booking_id
    assert body["status"] == "cancelled"
    assert body["total_price"] == "400.00"
    assert body["event"]["id"] == event_id
    assert seats_of(client, user_headers, event_id) == 10


def test_cancelled_booking_stays_in_my_bookings(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)
    user_headers = auth_headers(unique_email)
    booking_id = book(client, user_headers, event_id, 2)
    assert cancel(client, user_headers, booking_id).status_code == 200

    assert status_of(client, user_headers, booking_id) == "cancelled"


def test_cancelling_twice_returns_409_and_restores_seats_once(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=10)
    user_headers = auth_headers(unique_email)
    booking_id = book(client, user_headers, event_id, 4)

    first = cancel(client, user_headers, booking_id)
    second = cancel(client, user_headers, booking_id)

    assert first.status_code == 200
    assert second.status_code == 409
    assert second.json() == {"detail": "Booking already cancelled"}
    assert seats_of(client, user_headers, event_id) == 10


def test_other_user_cannot_cancel(
    client, admin_headers, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=10)
    alice = auth_headers(f"alice-{unique_code.lower()}@example.com")
    bob = auth_headers(f"bob-{unique_code.lower()}@example.com")
    booking_id = book(client, alice, event_id, 2)

    response = cancel(client, bob, booking_id)

    assert response.status_code == 403
    assert response.json() == {"detail": "You can only cancel your own bookings"}
    assert status_of(client, alice, booking_id) == "confirmed"
    assert seats_of(client, alice, event_id) == 8


def test_cancel_without_token_returns_401(client):
    response = client.post("/api/bookings/1/cancel")

    assert response.status_code == 401


def test_cancel_missing_booking_returns_404(client, unique_email, auth_headers):
    response = cancel(client, auth_headers(unique_email), 2000000000)

    assert response.status_code == 404
    assert response.json() == {"detail": "Booking not found"}


def test_cancel_with_non_integer_id_returns_422(client, unique_email, auth_headers):
    response = cancel(client, auth_headers(unique_email), "abc")

    assert response.status_code == 422


def test_cancel_after_event_started_returns_409(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=10)
    user_headers = auth_headers(unique_email)
    booking_id = book(client, user_headers, event_id, 2)
    moved = client.put(
        f"/api/events/{event_id}",
        json={
            "event_code": unique_code,
            "name": "Cancel Show",
            "venue": "Hall",
            "category": "concert",
            "event_datetime": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat(),
            "ticket_price": "100.00",
        },
        headers=admin_headers,
    )
    assert moved.status_code == 200

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Cancellation is not allowed after the event has started"
    }
    assert status_of(client, user_headers, booking_id) == "confirmed"