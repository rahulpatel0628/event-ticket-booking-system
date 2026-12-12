from datetime import datetime, timedelta, timezone


def create_event(client, headers, code, name="Listed Show") -> int:
    payload = {
        "event_code": code,
        "name": name,
        "venue": "Hall",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "100.00",
        "available_seats": 20,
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


def test_user_sees_own_booking_with_event_details(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, name="Rock Night")
    user_headers = auth_headers(unique_email)
    booking_id = book(client, user_headers, event_id, 2)

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == booking_id
    assert body[0]["tickets"] == 2
    assert body[0]["total_price"] == "200.00"
    assert body[0]["status"] == "confirmed"
    assert body[0]["event"]["id"] == event_id
    assert body[0]["event"]["name"] == "Rock Night"
    assert body[0]["event"]["event_code"] == unique_code
    assert "event_datetime" in body[0]["event"]


def test_user_does_not_see_other_users_bookings(
    client, admin_headers, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)
    alice = auth_headers(f"alice-{unique_code.lower()}@example.com")
    bob = auth_headers(f"bob-{unique_code.lower()}@example.com")
    book(client, alice, event_id, 1)

    response = client.get("/api/bookings/me", headers=bob)

    assert response.status_code == 200
    assert response.json() == []


def test_bookings_are_newest_first(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)
    user_headers = auth_headers(unique_email)
    first = book(client, user_headers, event_id, 1)
    second = book(client, user_headers, event_id, 1)

    response = client.get("/api/bookings/me", headers=user_headers)

    assert response.status_code == 200
    assert [b["id"] for b in response.json()] == [second, first]


def test_user_with_no_bookings_gets_empty_list(client, unique_email, auth_headers):
    response = client.get("/api/bookings/me", headers=auth_headers(unique_email))

    assert response.status_code == 200
    assert response.json() == []


def test_bookings_me_without_token_returns_401(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401