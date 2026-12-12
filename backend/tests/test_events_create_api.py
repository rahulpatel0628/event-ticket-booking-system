from datetime import datetime, timedelta, timezone


def event_payload(code: str, **overrides) -> dict:
    payload = {
        "event_code": code,
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "499.50",
        "available_seats": 100,
    }
    payload.update(overrides)
    return payload


def test_admin_can_create_event(client, admin_headers, unique_code):
    response = client.post(
        "/api/events", json=event_payload(unique_code), headers=admin_headers
    )

    assert response.status_code == 201
    body = response.json()
    assert body["id"] is not None
    assert body["event_code"] == unique_code
    assert body["name"] == "Rock Night"
    assert body["ticket_price"] == "499.50"
    assert body["available_seats"] == 100


def test_ordinary_user_cannot_create_event(client, unique_email, auth_headers, unique_code):
    response = client.post(
        "/api/events",
        json=event_payload(unique_code),
        headers=auth_headers(unique_email),
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin privileges required"}


def test_create_event_without_token_returns_401(client, unique_code):
    response = client.post("/api/events", json=event_payload(unique_code))

    assert response.status_code == 401


def test_duplicate_event_code_returns_409(client, admin_headers, unique_code):
    first = client.post(
        "/api/events", json=event_payload(unique_code), headers=admin_headers
    )
    second = client.post(
        "/api/events",
        json=event_payload(unique_code, name="Another Event"),
        headers=admin_headers,
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json() == {"detail": "Event code already exists"}


def test_negative_price_returns_422(client, admin_headers, unique_code):
    response = client.post(
        "/api/events",
        json=event_payload(unique_code, ticket_price="-1"),
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_naive_datetime_returns_422(client, admin_headers, unique_code):
    response = client.post(
        "/api/events",
        json=event_payload(unique_code, event_datetime="2030-01-01T18:00:00"),
        headers=admin_headers,
    )

    assert response.status_code == 422