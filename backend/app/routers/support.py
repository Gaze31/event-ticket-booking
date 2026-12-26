from sqlalchemy import select
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_support_key
from app.database import get_db
from app.models import Booking, SupportMessage, User
from app.schemas import SupportMessageCreate, SupportMessageRead

router = APIRouter(prefix="/api/support", tags=["support"])


@router.post("", response_model=SupportMessageRead, status_code=201)
def create_support_message(
    payload: SupportMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.booking_id is not None:
        booking = db.get(Booking, payload.booking_id)
        if booking is None or booking.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Booking not found")

    support_message = SupportMessage(
        user_id=current_user.id,
        booking_id=payload.booking_id,
        message=payload.message,
    )
    db.add(support_message)
    db.commit()
    db.refresh(support_message)
    return support_message

@router.get(
    "/inbox",
    response_model=list[SupportMessageRead],
    dependencies=[Depends(require_support_key)],
)
def list_new_messages(db: Session = Depends(get_db)):
    query = (
        select(SupportMessage)
        .where(SupportMessage.status == "new")
        .order_by(SupportMessage.id)
        .limit(5)
    )
    return db.scalars(query).all()