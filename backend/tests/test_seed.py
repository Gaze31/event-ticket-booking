from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import User
from app.seed import ensure_admin


def make_session(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path}/seed.db")
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine)()


def test_creates_an_admin(tmp_path):
    db = make_session(tmp_path)

    result = ensure_admin(db, "boss@example.com", "a-password")

    user = db.scalar(select(User).where(User.email == "boss@example.com"))
    assert result == "created"
    assert user.role == "admin"


def test_existing_user_is_promoted(tmp_path):
    db = make_session(tmp_path)
    db.add(User(email="boss@example.com", password_hash="x", role="user"))
    db.commit()

    result = ensure_admin(db, "boss@example.com", "a-password")

    user = db.scalar(select(User).where(User.email == "boss@example.com"))
    assert result == "promoted"
    assert user.role == "admin"


def test_running_twice_keeps_one_user(tmp_path):
    db = make_session(tmp_path)

    ensure_admin(db, "boss@example.com", "a-password")
    ensure_admin(db, "boss@example.com", "a-password")

    assert len(db.scalars(select(User)).all()) == 1