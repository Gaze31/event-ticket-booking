from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = "sqlite:///./tickets.db"

engine = create_engine(
    DATABASE_URL,
    connect_args ={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind= engine, autoflash = False)

class Base(DeclarativeBase):
    """Parent class for every database table."""

def get_db():
    """Give each request its own database session, and close it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()    