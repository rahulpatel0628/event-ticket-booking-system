from datetime import datetime, timedelta, timezone


def create_event(client, headers, code, days=30) -> int:
    payload = {
        "event_code": code,
        "name": "Detail Show",
        "venue": "Hall",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=days)).isoformat(),
        "ticket_price": "499.50",
        "available_seats": 12,
    }
    response = client.post("/api/events", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def test_user_can_get_an_event(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.get(f"/api/events/{event_id}", headers=auth_headers(unique_email))

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == event_id
    assert body["event_code"] == unique_code
    assert body["ticket_price"] == "499.50"
    assert body["available_seats"] == 12


def test_past_event_can_still_be_fetched(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, days=-1)

    response = client.get(f"/api/events/{event_id}", headers=auth_headers(unique_email))

    assert response.status_code == 200
    assert response.json()["id"] == event_id


def test_get_event_without_token_returns_401(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.get(f"/api/events/{event_id}")

    assert response.status_code == 401


def test_get_missing_event_returns_404(client, unique_email, auth_headers):
    response = client.get("/api/events/2000000000", headers=auth_headers(unique_email))

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


def test_get_event_with_non_integer_id_returns_422(client, unique_email, auth_headers):
    response = client.get("/api/events/abc", headers=auth_headers(unique_email))

    assert response.status_code == 422