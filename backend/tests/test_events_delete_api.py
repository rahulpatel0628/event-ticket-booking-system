from datetime import datetime, timedelta, timezone


def create_event(client, headers, code: str) -> int:
    payload = {
        "event_code": code,
        "name": "To Delete",
        "venue": "Hall",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "ticket_price": "100.00",
        "available_seats": 10,
    }
    response = client.post("/api/events", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def test_admin_can_delete_event(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 204
    assert response.content == b""


def test_deleted_event_disappears_from_list(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)
    client.delete(f"/api/events/{event_id}", headers=admin_headers)

    listing = client.get("/api/events", headers=admin_headers)

    assert listing.status_code == 200
    assert unique_code not in {e["event_code"] for e in listing.json()}


def test_deleting_twice_returns_404(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    first = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    second = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert first.status_code == 204
    assert second.status_code == 404
    assert second.json() == {"detail": "Event not found"}


def test_ordinary_user_cannot_delete_event(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.delete(
        f"/api/events/{event_id}", headers=auth_headers(unique_email)
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin privileges required"}


def test_delete_without_token_returns_401(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.delete(f"/api/events/{event_id}")

    assert response.status_code == 401


def test_delete_missing_event_returns_404(client, admin_headers):
    response = client.delete("/api/events/2000000000", headers=admin_headers)

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


def test_delete_with_non_integer_id_returns_422(client, admin_headers):
    response = client.delete("/api/events/abc", headers=admin_headers)

    assert response.status_code == 422

def test_delete_event_with_bookings_returns_409(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)
    booked = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=auth_headers(unique_email),
    )
    assert booked.status_code == 201

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 409
    assert response.json() == {"detail": "Event has bookings and cannot be deleted"}
    listing = client.get("/api/events", headers=admin_headers).json()
    assert unique_code in {e["event_code"] for e in listing}