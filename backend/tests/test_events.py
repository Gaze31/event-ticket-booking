from datetime import datetime, timedelta, timezone

def future_time(days=7):
    return (datetime.now(timezone.utc)+ timedelta(days=days)).isoformat()

def event_payload(**overrides):
    payload = {
        "code": "CONC-001",
        "name": "Rock Night",
        "venue":"City Arena",
        "category": "concert",
        "starts_at": future_time(),
        "ticket_price" : 499.0,
        "seats_available": 100,
    }
    payload.update(overrides)
    return payload

def test_admin_can_create_an_event(client, admin_headers):
    response = client.post("/api/events", json = event_payload(), headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["code"] == "CONC-001"
    assert body["seats_available"] == 100
    assert "id" in body

def test_normal_user_cannot_create_an_event(client, user_headers):
    response = client.post("/api/events", json = event_payload(), headers=user_headers)

    assert response.status_code == 403

def test_creating_an_event_requires_login(client):
    response = client.post("/api/events", json= event_payload())

    assert response.status_code == 401

def test_event_code_must_be_unique(client, admin_headers):
    client.post("/api/events", json = event_payload(), headers=admin_headers)

    response = client.post(
        "/api/events", json= event_payload(name="Other Show"), headers=admin_headers
    )

    assert response.status_code == 409
    assert "code" in response.json()["detail"].lower()

def test_list_events_is_empty_at_first(client):
    response = client.get("/api/events")

    assert response.status_code == 200
    assert response.json() == []

def test_anyone_can_list_events(client, admin_headers):
    client.post("/api/events", json=event_payload(), headers=admin_headers)
    client.post(
        "/api/events",
        json = event_payload(code="CONC-002", name = "Jazz Night"),
        headers = admin_headers,
    )

    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.json()) == 2

def test_list_events_can_filter_by_category(client, admin_headers):
    client.post("/api/events", json=event_payload(), headers=admin_headers)
    client.post(
        "/api/events",
        json=event_payload(code="SPORT-001", name="Cricket Final", category="sports"),
        headers=admin_headers,
    )

    response = client.get("/api/events", params={"category":"sports"})

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["code"] == "SPORT-001"


def test_get_one_event(client, admin_headers):
    created = client.post(
        "/api/events", json=event_payload(), headers= admin_headers
    ).json()

    response = client.get(f"/api/events/{created['id']}")

    assert response.status_code == 200
    assert response.json()["code"] == "CONC-001"

def test_get_missing_event_returns_404(client):
    response = client.get("/api/events/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"