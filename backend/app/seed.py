import os
from datetime import datetime, timedelta, timezone

import bcrypt
from sqlalchemy import select

from app.database import SessionLocal
from app.models import Event, User

DEMO_EVENTS = [
    {
        "code": "ROCK-NIGHT",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "Concert",
        "ticket_price": 499,
        "seats_available": 100,
        "days_from_now": 30,
    },
    {
        "code": "CITY-DERBY",
        "name": "City Derby Football Final",
        "venue": "Riverside Stadium",
        "category": "Sports",
        "ticket_price": 299,
        "seats_available": 150,
        "days_from_now": 45,
    },
    {
        "code": "STANDUP-LIVE",
        "name": "Stand-up Live",
        "venue": "Town Hall Theatre",
        "category": "Theatre",
        "ticket_price": 399,
        "seats_available": 60,
        "days_from_now": 20,
    },
    {
        "code": "JAZZ-EVENING",
        "name": "Jazz Evening",
        "venue": "Lakeside Hall",
        "category": "Concert",
        "ticket_price": 699,
        "seats_available": 80,
        "days_from_now": 60,
    },
]


def ensure_admin(db, email: str, password: str) -> str:
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        existing.role = "admin"
        db.commit()
        return "promoted"

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    db.add(User(email=email, password_hash=password_hash, role="admin"))
    db.commit()
    return "created"


def ensure_admin_from_env():
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")
    if not email or not password:
        return None
    with SessionLocal() as db:
        return ensure_admin(db, email, password)


def ensure_demo_events(db) -> int:
    if db.scalar(select(Event.id).limit(1)) is not None:
        return 0

    today = datetime.now(timezone.utc).replace(
        tzinfo=None, hour=14, minute=0, second=0, microsecond=0
    )
    for item in DEMO_EVENTS:
        fields = dict(item)
        days = fields.pop("days_from_now")
        db.add(Event(**fields, starts_at=today + timedelta(days=days)))
    db.commit()
    return len(DEMO_EVENTS)


def ensure_demo_events_from_env() -> int:
    if os.environ.get("SEED_DEMO_EVENTS") != "true":
        return 0
    with SessionLocal() as db:
        return ensure_demo_events(db)