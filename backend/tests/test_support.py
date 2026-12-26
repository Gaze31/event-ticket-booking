from tests.conftest import register_and_login
from tests.test_bookings import make_event


def test_user_can_send_a_message(client, user_headers):
    response = client.post(
        "/api/support",
        json={"message": "  How do I cancel?  "},
        headers=user_headers,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["message"] == "How do I cancel?"
    assert body["status"] == "new"
    assert body["booking_id"] is None
    assert "draft_reply" not in body


def test_message_requires_login(client):
    response = client.post("/api/support", json={"message": "Hello"})

    assert response.status_code == 401


def test_blank_message_is_refused(client, user_headers):
    response = client.post(
        "/api/support", json={"message": "   "}, headers=user_headers
    )

    assert response.status_code == 422


def test_cannot_use_someone_elses_booking(client, admin_headers, user_headers):
    event = make_event(client, admin_headers)
    booking = client.post(
        "/api/bookings",
        json={"event_id": event["id"], "quantity": 1},
        headers=user_headers,
    ).json()
    other_headers = register_and_login(client, "other@example.com")
    payload = {"message": "Cancel this", "booking_id": booking["id"]}

    owner = client.post("/api/support", json=payload, headers=user_headers)
    other = client.post("/api/support", json=payload, headers=other_headers)

    assert owner.status_code == 201
    assert other.status_code == 404