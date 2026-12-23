from datetime import datetime, timedelta, timezone
import pytest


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

def test_user_sees_only_their_own_bookings(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)
    client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity": 2},
        headers=user_headers,
    )

    mine = client.get("/api/bookings", headers=user_headers)
    others = client.get("/api/bookings", headers=admin_headers)

    assert mine.status_code == 200
    assert len(mine.json()) == 1
    assert mine.json()[0]["quantity"] == 2
    assert others.json() == []


def test_listing_bookings_requires_login(client):
    response = client.get("/api/bookings")

    assert response.status_code == 401    

def test_cannot_book_zero_tickets(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)

    response = client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity": 0},
        headers=user_headers,
    )

    assert response.status_code == 422


def test_cannot_book_more_than_ten_tickets_at_once(
    client, admin_headers, user_headers
):
    event = make_event(client, admin_headers, seats=100)

    response = client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity": 11},
        headers=user_headers,
    )

    assert response.status_code == 422


def test_booking_a_missing_event_returns_404(client, user_headers):
    response = client.post(
        "/api/bookings",
        json={"event_id": 9999, "quantity": 1},
        headers=user_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"

def book(client, user_headers, event_id, quantity=3):
    response = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": quantity},
        headers=user_headers,
    )
    return response.json()


def test_user_can_cancel_a_booking_and_seats_return(
    client, admin_headers, user_headers
):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel", headers=user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    updated = client.get(f"/api/events/{event['id']}").json()
    assert updated["seats_available"] == 100


def test_cancelling_twice_returns_409_and_seats_do_not_double(
    client, admin_headers, user_headers
):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)
    url = f"/api/bookings/{booking['id']}/cancel"
    client.post(url, headers=user_headers)

    second = client.post(url, headers=user_headers)

    assert second.status_code == 409
    updated = client.get(f"/api/events/{event['id']}").json()
    assert updated["seats_available"] == 100


def test_cannot_cancel_someone_elses_booking(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel", headers=admin_headers
    )

    assert response.status_code == 404

def test_partial_cancel_keeps_booking_and_returns_only_those_seats(
    client, admin_headers, user_headers
):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        json={"quantity": 1},
        headers=user_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "confirmed"
    assert body["quantity"] == 2
    assert body["total_price"] == pytest.approx(booking["total_price"] / 3 * 2)
    updated = client.get(f"/api/events/{event['id']}").json()
    assert updated["seats_available"] == 98


def test_cannot_cancel_more_tickets_than_booked(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        json={"quantity": 4},
        headers=user_headers,
    )

    assert response.status_code == 400
    updated = client.get(f"/api/events/{event['id']}").json()
    assert updated["seats_available"] == 97


def test_cancel_quantity_zero_is_rejected(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)

    response = client.post(
        f"/api/bookings/{booking['id']}/cancel",
        json={"quantity": 0},
        headers=user_headers,
    )

    assert response.status_code == 422


def test_cancelling_in_two_steps_ends_cancelled_and_all_seats_return(
    client, admin_headers, user_headers
):
    event = make_event(client, admin_headers)
    booking = book(client, user_headers, event["id"], 3)
    url = f"/api/bookings/{booking['id']}/cancel"

    client.post(url, json={"quantity": 1}, headers=user_headers)
    last = client.post(url, json={"quantity": 2}, headers=user_headers)

    assert last.status_code == 200
    assert last.json()["status"] == "cancelled"
    updated = client.get(f"/api/events/{event['id']}").json()
    assert updated["seats_available"] == 100



def test_total_price_is_exact(client, admin_headers, user_headers):
    event = client.post(
        "/api/events",
        json={
            "code": "EXACT-1",
            "name": "Show",
            "venue": "Hall",
            "category": "music",
            "starts_at": "2030-01-01T10:00:00Z",
            "ticket_price": 0.1,
            "seats_available": 10,
        },
        headers=admin_headers,
    ).json()

    booking = client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity": 3},
        headers=user_headers,
    ).json()

    assert booking["total_price"] == 0.3    