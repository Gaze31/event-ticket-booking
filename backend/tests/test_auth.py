def register_user(client, email="asha@example.com", password="Secret123"):
    return client.post(
        "/api/auth/register",
        json={"email": email, "password":password},
    )

def test_login_with_correct_password_returns_token(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={"email": "asha@example.com","password":"Secret123"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]

def test_login_with_wrong_password_is_rejected(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={"email":"asha@example.com", "password":"WrongPass1"},
    )
    assert response.status_code == 401
def test_login_with_unknown_email_is_rejected(client):
    response = client.post(
        "/api/auth/login",
        json={"email":"nobody@example.com", "password":"Secret123"}
    )    

    assert response.status_code == 401

def test_register_returns_created_user_without_password(client):
    response = client.post(
        "/api/auth/register",
        json = {"email": "asha@example.com", "password":"Secret123"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert "id" in body
    assert "password" not in body

def test_register_rejects_duplicate_email(client):
    payload = {"email": "asha@example.com","password": "Secret123"}
    client.post("/api/auth/register", json = payload)

    response = client.post("/api/auth/register", json = payload)

    assert response.status_code == 409
    assert "already" in response.json()["detail"].lower()

def test_register_gives_each_user_a_different_id(client):
    first = client.post(
        "/api/auth/register",
        json ={"email": "a@example.com", "password":"Secret123"},
    )    
    second = client.post(
        "/api/auth/register",
        json = {"email": "b@example.com", "password": "Secret123"},
    )


    assert first.json()["id"] != second.json()["id"]


def login_token(client, email="asha@example.com", password="Secret123"):
    register_user(client, email, password)
    response = client.post(
        "/api/auth/login",
        json={"email":email, "password":password},
    )
    return response.json()["access_token"]

def test_me_requires_a_token(client):
    response = client.get("/api/users/me")

    assert response.status_code == 401

def test_me_rejects_an_invalid_token(client):
    response = client.get(
        "/api/users/me",
        headers={"Authorization": "Bearer not-a-real-token"},
    )

    assert response.status_code == 401

def test_me_returns_the_logged_in_user(client):
    token = login_token(client)

    response = client.get(
        "/api/users/me",
        headers={"Authorization":f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "asha@example.com"

def test_register_rejects_a_password_that_is_too_long(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "long@example.com", "password": "a" * 80},
    )

    assert response.status_code == 422


def test_login_with_a_password_that_is_too_long_is_rejected(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={"email": "asha@example.com", "password": "a" * 80},
    )

    assert response.status_code == 401