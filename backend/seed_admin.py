import os
import sys

import bcrypt
from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import User


def main():
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")
    if not email or not password:
        print("Set ADMIN_EMAIL and ADMIN_PASSWORD first")
        sys.exit(1)

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing:
            existing.role = "admin"
            print("Existing user promoted to admin")
        else:
            password_hash = bcrypt.hashpw(
                password.encode(), bcrypt.gensalt()
            ).decode()
            db.add(User(email=email, password_hash=password_hash, role="admin"))
            print("Admin user created")
        db.commit()


if __name__ == "__main__":
    main()