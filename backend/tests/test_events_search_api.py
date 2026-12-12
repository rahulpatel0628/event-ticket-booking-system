from datetime import datetime, timedelta, timezone


def create_event(
    client,
    headers,
    code: str,
    marker: str,
    *,
    days: int = 10,
    category: str = "concert",
    price: str = "100.00",
) -> None:
    payload = {
        "event_code": code,
        "name": f"{marker} Show",
        "venue": "City Arena",
        "category": category,
        "event_datetime": (datetime.now(timezone.utc) + timedelta(days=days)).isoformat(),
        "ticket_price": price,
        "available_seats": 50,
    }
    response = client.post("/api/events", json=payload, headers=headers)
    assert response.status_code == 201


def search(client, headers, **params):
    return client.get("/api/events/search", params=params, headers=headers)


def test_user_can_search_by_name(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    create_event(client, admin_headers, f"{unique_code}-1", unique_code)
    create_event(client, admin_headers, "OTHER-" + unique_code, "Unrelated")

    response = search(client, auth_headers(unique_email), name=unique_code.lower())

    assert response.status_code == 200
    assert [e["event_code"] for e in response.json()] == [f"{unique_code}-1"]


def test_search_without_token_returns_401(client):
    response = client.get("/api/events/search", params={"name": "rock"})

    assert response.status_code == 401


def test_search_filters_combine(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    create_event(client, admin_headers, f"{unique_code}-HIT", unique_code, price="150.00")
    create_event(
        client, admin_headers, f"{unique_code}-CAT", unique_code,
        category="sports", price="150.00",
    )
    create_event(client, admin_headers, f"{unique_code}-PRICE", unique_code, price="900.00")

    response = search(
        client,
        auth_headers(unique_email),
        name=unique_code,
        category="concert",
        max_price="200",
    )

    assert response.status_code == 200
    assert [e["event_code"] for e in response.json()] == [f"{unique_code}-HIT"]


def test_search_by_date_range(
    client, admin_headers, unique_email, auth_headers, unique_code
):
    now = datetime.now(timezone.utc)
    create_event(client, admin_headers, f"{unique_code}-EARLY", unique_code, days=10)
    create_event(client, admin_headers, f"{unique_code}-MID", unique_code, days=20)
    create_event(client, admin_headers, f"{unique_code}-LATE", unique_code, days=30)

    response = search(
        client,
        auth_headers(unique_email),
        name=unique_code,
        date_from=(now + timedelta(days=15)).isoformat(),
        date_to=(now + timedelta(days=25)).isoformat(),
    )

    assert response.status_code == 200
    assert [e["event_code"] for e in response.json()] == [f"{unique_code}-MID"]


def test_search_with_no_matches_returns_empty_list(
    client, unique_email, auth_headers, unique_code
):
    response = search(client, auth_headers(unique_email), name=f"nomatch-{unique_code}")

    assert response.status_code == 200
    assert response.json() == []


def test_reversed_price_range_returns_422(client, unique_email, auth_headers):
    response = search(
        client, auth_headers(unique_email), min_price="500", max_price="100"
    )

    assert response.status_code == 422


def test_reversed_date_range_returns_422(client, unique_email, auth_headers):
    now = datetime.now(timezone.utc)
    response = search(
        client,
        auth_headers(unique_email),
        date_from=(now + timedelta(days=5)).isoformat(),
        date_to=now.isoformat(),
    )

    assert response.status_code == 422


def test_negative_price_returns_422(client, unique_email, auth_headers):
    response = search(client, auth_headers(unique_email), min_price="-1")

    assert response.status_code == 422


def test_blank_name_returns_422(client, unique_email, auth_headers):
    response = search(client, auth_headers(unique_email), name="   ")

    assert response.status_code == 422
    