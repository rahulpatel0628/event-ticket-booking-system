from datetime import datetime, timedelta, timezone


def event_payload(code: str, starts_at: datetime) -> dict:
    return {
        "event_code": code,
        "name": f"Event {code}",
        "venue": "City Arena",
        "category": "concert",
        "event_datetime": starts_at.isoformat(),
        "ticket_price": "499.50",
        "available_seats": 100,
    }


def create_event(client, headers, code: str, starts_at: datetime) -> None:
    response = client.post(
        "/api/events", json=event_payload(code, starts_at), headers=headers
    )
    assert response.status_code == 201


def test_ordinary_user_can_list_upcoming_events(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    future = datetime.now(timezone.utc) + timedelta(days=10)
    create_event(client, admin_headers, unique_code, future)

    response = client.get("/api/events", headers=auth_headers(unique_email))

    assert response.status_code == 200
    events = {e["event_code"]: e for e in response.json()}
    assert unique_code in events
    assert events[unique_code]["ticket_price"] == "499.50"
    assert events[unique_code]["available_seats"] == 100


def test_list_events_without_token_returns_401(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def test_list_excludes_past_events(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    past = datetime.now(timezone.utc) - timedelta(days=1)
    create_event(client, admin_headers, unique_code, past)

    response = client.get("/api/events", headers=auth_headers(unique_email))

    codes = {e["event_code"] for e in response.json()}
    assert response.status_code == 200
    assert unique_code not in codes


def test_list_is_ordered_soonest_first(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    now = datetime.now(timezone.utc)
    create_event(client, admin_headers, f"{unique_code}-C", now + timedelta(days=30))
    create_event(client, admin_headers, f"{unique_code}-A", now + timedelta(days=10))
    create_event(client, admin_headers, f"{unique_code}-B", now + timedelta(days=20))

    response = client.get("/api/events", headers=auth_headers(unique_email))

    mine = [
        e["event_code"]
        for e in response.json()
        if e["event_code"].startswith(unique_code)
    ]
    assert mine == [f"{unique_code}-A", f"{unique_code}-B", f"{unique_code}-C"]