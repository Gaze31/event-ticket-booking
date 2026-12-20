from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import Event, User
from app.seed import ensure_admin, ensure_demo_events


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

def test_demo_events_are_added_to_an_empty_database(tmp_path):
    db = make_session(tmp_path)

    added = ensure_demo_events(db)

    events = db.scalars(select(Event)).all()
    assert added == 4
    assert len(events) == 4
    assert all(event.seats_available > 0 for event in events)


def test_demo_events_are_not_added_twice(tmp_path):
    db = make_session(tmp_path)
    ensure_demo_events(db)

    added_again = ensure_demo_events(db)

    assert added_again == 0
    assert len(db.scalars(select(Event)).all()) == 4


def test_demo_events_skipped_when_an_event_already_exists(tmp_path):
    db = make_session(tmp_path)
    ensure_demo_events(db)
    db.query(Event).filter(Event.code != "ROCK-NIGHT").delete()
    db.commit()

    added = ensure_demo_events(db)

    assert added == 0
    assert len(db.scalars(select(Event)).all()) == 1