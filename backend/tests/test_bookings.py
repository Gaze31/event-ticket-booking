from datetime import datetime, timedelta, timezone


def make_event(client, admin_headers, seats=100):
    payload ={
        "code": "CONC-001",
        "name": "RockNight",
        "venue":"City Arena",
        "category": "concert",
        "starts_at":(datetime.now(timezone.utc)+ timedelta(days=7)).isoformat(),
        "ticket_price":500.0,
        "seats_available":seats,
    }
    response = client.post("/api/events", json=payload, headers=admin_headers)
    return response.json()

def test_user_can_book_tickets(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)

    response = client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity":3},
        headers=user_headers,
    )

    assert response.status_code ==201
    body = response.json()
    assert body["event_id"] == event["id"]
    assert body["quantity"] == 3
    assert body["total_price"] == 1500.0

    updated = client.get(f"/api/events/{event['id']}").json()
    assert updated["seats_available"] == 97

def test_bookings_requires_login(client, admin_headers):
    event = make_event(client, admin_headers)

    response = client.post(
        "/api/bookings", json={"event_id": event["id"], "quantity":1}
    )

    assert response.status_code == 401

def test_cannot_book_more_seats_than_available(client, admin_headers, user_headers):
    event = make_event(client, admin_headers, seats =2)

    response = client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity":3},
        headers = user_headers 
    )    

    assert response.status_code == 409
    assert "seats" in response.json()["detail"].lower()