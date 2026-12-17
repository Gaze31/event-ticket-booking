from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import require_admin
from app.database import get_db
from app.models import Event
from app.schemas import EventCreate, EventRead

router = APIRouter(prefix="/api/events", tags=["Events"])

@router.post(
    "",
    response_model= EventRead,
    status_code=201,
    dependencies=[Depends(require_admin)],
)
def create_event(payload:EventCreate, db:Session = Depends(get_db)):
    existing = db.scalar(select(Event).where(Event.code == payload.code))
    if existing:
        raise HTTPException(status_code=409, detail="Event code already exists")

    event = Event(**payload.model_dump())
    db.add(event)
    db.commit()
    db.refresh(event)
    return event

@router.get("", response_model=list[EventRead])
def list_events(category:str | None = None, db:Session = Depends(get_db)):
    query = select(Event).order_by(Event.starts_at)
    if category is not None:
        query = query.where(Event.category == category)
    return db.scalars(query).all()  

@router.get("/{event_id}", response_model=EventRead)
def get_event(event_id: int, db:Session = Depends(get_db)):
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return event  