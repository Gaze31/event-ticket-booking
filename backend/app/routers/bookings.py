from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session


from app.auth import get_current_user
from app.database import get_db
from app.models import Booking, Event, User
from app.schemas import BookingCancel, BookingCreate, BookingRead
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
    payload: BookingCancel | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    booking = db.get(Booking, booking_id)
    if booking is None or booking.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status != "confirmed":
        raise HTTPException(status_code=409, detail="Booking already cancelled")

    cancel_qty = booking.quantity
    if payload is not None and payload.quantity is not None:
        cancel_qty = payload.quantity

    if cancel_qty > booking.quantity:
        raise HTTPException(
            status_code=400, detail="Cannot cancel more tickets than you booked"
        )

    if cancel_qty == booking.quantity:
        values = {"status": "cancelled"}
    else:
        remaining = booking.quantity - cancel_qty
        values = {
            "quantity": remaining,
            "total_price": booking.total_price / booking.quantity * remaining,
        }

    result = db.execute(
        update(Booking)
        .where(
            Booking.id == booking.id,
            Booking.status == "confirmed",
            Booking.quantity == booking.quantity,
        )
        .values(**values)
    )
    if result.rowcount == 0:
        raise HTTPException(
            status_code=409, detail="Booking was changed, please try again"
        )

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + cancel_qty)
    )
    db.commit()
    db.refresh(booking)
    return booking