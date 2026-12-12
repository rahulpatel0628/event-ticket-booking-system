from datetime import datetime, timedelta, timezone


def create_payload(code: str, seats: int = 40) -> dict:
    return {
        "event_code": code,
        "name": "Original",
        "venue": "Old Venue",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "100.00",
        "available_seats": seats,
    }


def update_payload(code: str, **overrides) -> dict:
    payload = {
        "event_code": code,
        "name": "Renamed",
        "venue": "New Venue",
        "category": "theatre",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=60)).isoformat(),
        "ticket_price": "250.00",
    }
    payload.update(overrides)
    return payload


def create_event(client, headers, code: str, seats: int = 40) -> int:
    response = client.post(
        "/api/events", json=create_payload(code, seats), headers=headers
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_admin_can_update_event(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(unique_code),
        headers=admin_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == event_id
    assert body["name"] == "Renamed"
    assert body["venue"] == "New Venue"
    assert body["category"] == "theatre"
    assert body["ticket_price"] == "250.00"


def test_update_may_keep_own_code(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(unique_code),
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["event_code"] == unique_code


def test_update_ignores_client_supplied_seats(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code, seats=40)

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(unique_code, available_seats=999),
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 40


def test_ordinary_user_cannot_update_event(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(unique_code),
        headers=auth_headers(unique_email),
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin privileges required"}


def test_update_without_token_returns_401(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.put(
        f"/api/events/{event_id}", json=update_payload(unique_code)
    )

    assert response.status_code == 401


def test_update_missing_event_returns_404(client, admin_headers, unique_code):
    response = client.put(
        "/api/events/2000000000",
        json=update_payload(unique_code),
        headers=admin_headers,
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


def test_update_to_another_events_code_returns_409(
    client, admin_headers, unique_code
):
    create_event(client, admin_headers, f"{unique_code}-TAKEN")
    event_id = create_event(client, admin_headers, f"{unique_code}-MINE")

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(f"{unique_code}-TAKEN"),
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Event code already exists"}


def test_update_with_negative_price_returns_422(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(unique_code, ticket_price="-1"),
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_update_with_naive_datetime_returns_422(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.put(
        f"/api/events/{event_id}",
        json=update_payload(unique_code, event_datetime="2030-01-01T18:00:00"),
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_update_with_non_integer_id_returns_422(client, admin_headers, unique_code):
    response = client.put(
        "/api/events/abc",
        json=update_payload(unique_code),
        headers=admin_headers,
    )

    assert response.status_code == 422