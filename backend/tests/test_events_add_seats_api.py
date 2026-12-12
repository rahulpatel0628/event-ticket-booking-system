from datetime import datetime, timedelta, timezone


def create_event(client, headers, code: str, seats: int = 10) -> int:
    payload = {
        "event_code": code,
        "name": "Seat Test",
        "venue": "Hall",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "100.00",
        "available_seats": seats,
    }
    response = client.post("/api/events", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def add_seats(client, headers, event_id, body):
    return client.post(
        f"/api/events/{event_id}/add-seats", json=body, headers=headers
    )


def test_admin_can_add_seats(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code, seats=10)

    response = add_seats(client, admin_headers, event_id, {"seats": 25})

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == event_id
    assert body["available_seats"] == 35


def test_adding_seats_twice_accumulates(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code, seats=10)

    first = add_seats(client, admin_headers, event_id, {"seats": 5})
    second = add_seats(client, admin_headers, event_id, {"seats": 7})

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["available_seats"] == 22


def test_sold_out_event_can_receive_seats(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code, seats=0)

    response = add_seats(client, admin_headers, event_id, {"seats": 20})

    assert response.status_code == 200
    assert response.json()["available_seats"] == 20


def test_ordinary_user_cannot_add_seats(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = add_seats(
        client, auth_headers(unique_email), event_id, {"seats": 5}
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin privileges required"}


def test_add_seats_without_token_returns_401(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 5}
    )

    assert response.status_code == 401


def test_add_seats_to_missing_event_returns_404(client, admin_headers):
    response = add_seats(client, admin_headers, 2000000000, {"seats": 5})

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


def test_zero_seats_returns_422(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = add_seats(client, admin_headers, event_id, {"seats": 0})

    assert response.status_code == 422


def test_negative_seats_returns_422(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = add_seats(client, admin_headers, event_id, {"seats": -5})

    assert response.status_code == 422


def test_fractional_seats_returns_422(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = add_seats(client, admin_headers, event_id, {"seats": 1.5})

    assert response.status_code == 422


def test_missing_body_field_returns_422(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = add_seats(client, admin_headers, event_id, {})

    assert response.status_code == 422


def test_non_integer_event_id_returns_422(client, admin_headers):
    response = add_seats(client, admin_headers, "abc", {"seats": 5})

    assert response.status_code == 422