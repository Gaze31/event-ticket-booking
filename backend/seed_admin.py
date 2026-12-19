import os
import sys

from app.database import Base, SessionLocal, engine
from app.seed import ensure_admin


def main():
    email = os.environ.get("ADMIN_EMAIL")
    password = os.environ.get("ADMIN_PASSWORD")
    if not email or not password:
        print("Set ADMIN_EMAIL and ADMIN_PASSWORD first")
        sys.exit(1)

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        result = ensure_admin(db, email, password)
    print(f"Admin user {result}")


if __name__ == "__main__":
    main()