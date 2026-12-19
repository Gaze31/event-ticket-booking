import os

import bcrypt
from sqlalchemy import select

from app.database import SessionLocal
from app.models import User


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