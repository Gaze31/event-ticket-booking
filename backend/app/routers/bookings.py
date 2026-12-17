from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session


from app.auth import get_current_user
from app.database import get_db
from app.models import Booking, Event, User
from app.schemas import BookingCreate, BookingRead

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

@router.post("", response_model=BookingRead, status_code=201)
def create_booking(
    payload:BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = db.get(Event, payload.event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")

    result = db.execute(
        update(Event)
        .where(
            Event.id == event.id,
            Event.seats_available >= payload.quantity,
        )
        .values(seats_available=Event.seats_available - payload.quantity)
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=409, detail="Not enough seats available")

    booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        quantity=payload.quantity,
        total_price=event.ticket_price * payload.quantity,
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.get("", response_model=list[BookingRead])
def list_my_bookings(
    db:Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(Booking)
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.id)
    )
    return db.scalars(query).all()

@router.post("/{booking_id}/cancel", response_model=BookingRead)
def cancel_booking(
    booking_id: int,
    db:Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Booking not found")

    result = db.execute(
        update(Booking)
        .where(Booking.id == booking.id, Booking.status == "confirmed")
        .values(status= "cancelled")
    )
    if result.rowcount == 0:
        raise HTTPException(status_code=409, detail="Booking already cancelled")

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.quantity)
    )
    db.commit()
    db.refresh(booking)
    return booking
 