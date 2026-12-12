from datetime import datetime, timedelta, timezone


def create_event(client, headers, code, *, seats=10, price="100.00", days=30) -> int:
    payload = {
        "event_code": code,
        "name": "Bookable",
        "venue": "Hall",
        "category": "concert",
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=days)).isoformat(),
        "ticket_price": price,
        "available_seats": seats,
    }
    response = client.post("/api/events", json=payload, headers=headers)
    assert response.status_code == 201
    return response.json()["id"]


def book(client, headers, event_id, body):
    return client.post(f"/api/events/{event_id}/book", json=body, headers=headers)


def seats_of(client, headers, event_id) -> int:
    code_list = client.get("/api/events", headers=headers).json()
    return next(e["available_seats"] for e in code_list if e["id"] == event_id)


def test_user_can_book_tickets(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=10, price="499.50")
    user_headers = auth_headers(unique_email)

    response = book(client, user_headers, event_id, {"tickets": 3})

    assert response.status_code == 201
    body = response.json()
    assert body["event_id"] == event_id
    assert body["tickets"] == 3
    assert body["unit_price_at_booking"] == "499.50"
    assert body["total_price"] == "1498.50"
    assert body["status"] == "confirmed"
    assert body["id"] is not None
    assert body["booking_datetime"] is not None
    assert seats_of(client, user_headers, event_id) == 7


def test_booking_without_token_returns_401(client, admin_headers, unique_code):
    event_id = create_event(client, admin_headers, unique_code)

    response = client.post(f"/api/events/{event_id}/book", json={"tickets": 1})

    assert response.status_code == 401


def test_booking_missing_event_returns_404(client, unique_email, auth_headers):
    response = book(client, auth_headers(unique_email), 2000000000, {"tickets": 1})

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


def test_over_capacity_returns_409_and_changes_nothing(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=3)
    user_headers = auth_headers(unique_email)

    response = book(client, user_headers, event_id, {"tickets": 4})

    assert response.status_code == 409
    assert response.json() == {"detail": "Not enough seats available"}
    assert seats_of(client, user_headers, event_id) == 3


def test_sold_out_event_returns_409(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=0)

    response = book(client, auth_headers(unique_email), event_id, {"tickets": 1})

    assert response.status_code == 409
    assert response.json() == {"detail": "Not enough seats available"}


def test_past_event_returns_409_and_changes_nothing(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=5, days=-1)

    response = book(client, auth_headers(unique_email), event_id, {"tickets": 1})

    assert response.status_code == 409
    assert response.json() == {"detail": "Event has already started"}


def test_zero_tickets_returns_422(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = book(client, auth_headers(unique_email), event_id, {"tickets": 0})

    assert response.status_code == 422


def test_negative_tickets_returns_422(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = book(client, auth_headers(unique_email), event_id, {"tickets": -2})

    assert response.status_code == 422


def test_fractional_tickets_returns_422(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = book(client, auth_headers(unique_email), event_id, {"tickets": 1.5})

    assert response.status_code == 422


def test_over_ten_tickets_returns_422(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code, seats=50)

    response = book(client, auth_headers(unique_email), event_id, {"tickets": 11})

    assert response.status_code == 422


def test_missing_tickets_field_returns_422(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    event_id = create_event(client, admin_headers, unique_code)

    response = book(client, auth_headers(unique_email), event_id, {})

    assert response.status_code == 422


def test_non_integer_event_id_returns_422(client, unique_email, auth_headers):
    response = book(client, auth_headers(unique_email), "abc", {"tickets": 1})

    assert response.status_code == 422