import pytest
import os

os.environ["DATABASE_URL"] = "sqlite://"
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import models  # noqa: F401  (importing registers the tables)
from app.database import Base, get_db
from app.main import app
from app.models import User


@pytest.fixture
def session_factory(tmp_path):
    """A factory for sessions on a brand-new database file for each test."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False)


@pytest.fixture
def client(session_factory):
    """A test client wired to the test database."""

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def register_and_login(client, email, password="Secret123"):
    client.post("/api/auth/register", json={"email": email, "password": password})
    response = client.post(
        "/api/auth/login", json={"email": email, "password": password}
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def user_headers(client):
    """Authorization headers for a normal user."""
    return register_and_login(client, "user@example.com")


@pytest.fixture
def admin_headers(client, session_factory):
    """Authorization headers for an admin user."""
    client.post(
        "/api/auth/register",
        json={"email": "admin@example.com", "password": "Secret123"},
    )
    with session_factory() as db:
        admin = db.scalar(select(User).where(User.email == "admin@example.com"))
        admin.role = "admin"
        db.commit()
    return register_and_login(client, "admin@example.com")