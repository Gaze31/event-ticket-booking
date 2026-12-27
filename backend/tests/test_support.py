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


def test_inbox_needs_the_right_key(client, monkeypatch):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")

    missing = client.get("/api/support/inbox")
    wrong = client.get("/api/support/inbox", headers={"X-Support-Key": "wrong"})

    assert missing.status_code == 401
    assert wrong.status_code == 401


def test_inbox_is_closed_when_no_key_is_set(client, monkeypatch):
    monkeypatch.delenv("SUPPORT_API_KEY", raising=False)

    response = client.get("/api/support/inbox", headers={"X-Support-Key": "any"})

    assert response.status_code == 401


def test_inbox_shows_new_messages(client, user_headers, monkeypatch):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")
    client.post("/api/support", json={"message": "First"}, headers=user_headers)
    client.post("/api/support", json={"message": "Second"}, headers=user_headers)

    response = client.get("/api/support/inbox", headers={"X-Support-Key": "right-key"})

    assert response.status_code == 200
    assert [item["message"] for item in response.json()] == ["First", "Second"]

def send_draft(client, category="cancellation"):
    draft = {"id": 1, "category": category, "draft_reply": "Open My bookings."}
    return client.post(
        "/api/support/drafts",
        json={"drafts": [draft]},
        headers={"X-Support-Key": "right-key"},
    )


def test_draft_is_saved_only_once(client, user_headers, monkeypatch):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")
    client.post("/api/support", json={"message": "Cancel?"}, headers=user_headers)

    first = send_draft(client)
    second = send_draft(client)
    inbox = client.get("/api/support/inbox", headers={"X-Support-Key": "right-key"})

    assert first.json() == {"saved": 1}
    assert second.json() == {"saved": 0}
    assert inbox.json() == []


def test_made_up_category_is_refused(client, monkeypatch):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")

    response = send_draft(client, category="angry")

    assert response.status_code == 422


def test_drafts_need_the_key(client):
    response = client.post("/api/support/drafts", json={"drafts": []})

    assert response.status_code == 401


def test_admin_can_fix_and_approve_a_draft(
    client, user_headers, admin_headers, monkeypatch
):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")
    client.post("/api/support", json={"message": "Cancel?"}, headers=user_headers)
    send_draft(client)

    drafts = client.get("/api/support/drafts", headers=admin_headers).json()
    url = f"/api/support/{drafts[0]['id']}/approve"
    first = client.post(url, json={"reply": "Hi! Open My bookings."}, headers=admin_headers)
    second = client.post(url, json={"reply": "Again"}, headers=admin_headers)

    assert drafts[0]["draft_reply"] == "Open My bookings."
    assert first.json()["status"] == "answered"
    assert second.status_code == 409
    assert client.get("/api/support/drafts", headers=admin_headers).json() == []


def test_customer_cannot_see_or_approve_drafts(client, user_headers, monkeypatch):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")
    client.post("/api/support", json={"message": "Cancel?"}, headers=user_headers)
    send_draft(client)

    seen = client.get("/api/support/drafts", headers=user_headers)
    approved = client.post(
        "/api/support/1/approve", json={"reply": "Free tickets!"}, headers=user_headers
    )

    assert seen.status_code == 403
    assert approved.status_code == 403


def test_cannot_approve_before_the_ai_has_answered(client, user_headers, admin_headers):
    client.post("/api/support", json={"message": "Cancel?"}, headers=user_headers)

    response = client.post(
        "/api/support/1/approve", json={"reply": "Hi"}, headers=admin_headers
    )

    assert response.status_code == 409



def test_customer_sees_the_reply_only_after_approval(
    client, user_headers, admin_headers, monkeypatch
):
    monkeypatch.setenv("SUPPORT_API_KEY", "right-key")
    client.post("/api/support", json={"message": "Cancel?"}, headers=user_headers)
    send_draft(client)

    before = client.get("/api/support", headers=user_headers).json()
    client.post(
        "/api/support/1/approve", json={"reply": "Hi! It is easy."}, headers=admin_headers
    )
    after = client.get("/api/support", headers=user_headers).json()

    assert before[0]["status"] == "waiting"
    assert before[0]["reply"] is None
    assert after[0]["status"] == "answered"
    assert after[0]["reply"] == "Hi! It is easy."


def test_customer_sees_only_their_own_messages(client, user_headers, admin_headers):
    client.post("/api/support", json={"message": "Mine"}, headers=user_headers)

    response = client.get("/api/support", headers=admin_headers)

    assert response.json() == []


def test_my_messages_need_login(client):
    assert client.get("/api/support").status_code == 401    