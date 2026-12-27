from sqlalchemy import select
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import DraftBatch, SupportMessageCreate, SupportMessageRead, MyMessageRead

from app.auth import get_current_user, require_admin, require_support_key
from app.database import get_db
from app.models import Booking, SupportMessage, User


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

from app.schemas import (
    DraftBatch,
    DraftRead,
    ReplyApprove,
    SupportMessageCreate,
    SupportMessageRead,
)

@router.post("/drafts", dependencies=[Depends(require_support_key)])
def save_drafts(payload: DraftBatch, db: Session = Depends(get_db)):
    saved = 0
    for item in payload.drafts:
        support_message = db.get(SupportMessage, item.id)
        if support_message is None or support_message.status != "new":
            continue
        support_message.category = item.category
        support_message.draft_reply = item.draft_reply
        support_message.status = "drafted"
        saved += 1
    db.commit()
    return {"saved": saved}

@router.get(
    "/drafts",
    response_model=list[DraftRead],
    dependencies=[Depends(require_admin)],
)
def list_drafts(db: Session = Depends(get_db)):
    query = (
        select(SupportMessage)
        .where(SupportMessage.status == "drafted")
        .order_by(SupportMessage.id)
    )
    return db.scalars(query).all()


@router.post(
    "/{message_id}/approve",
    response_model=SupportMessageRead,
    dependencies=[Depends(require_admin)],
)
def approve_reply(
    message_id: int, payload: ReplyApprove, db: Session = Depends(get_db)
):
    support_message = db.get(SupportMessage, message_id)
    if support_message is None:
        raise HTTPException(status_code=404, detail="Message not found")
    if support_message.status != "drafted":
        raise HTTPException(status_code=409, detail="This message is not waiting")
    support_message.draft_reply = payload.reply
    support_message.status = "answered"
    db.commit()
    db.refresh(support_message)
    return support_message



@router.get("", response_model=list[MyMessageRead])
def list_my_messages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = (
        select(SupportMessage)
        .where(SupportMessage.user_id == current_user.id)
        .order_by(SupportMessage.id.desc())
    )
    messages = []
    for item in db.scalars(query):
        answered = item.status == "answered"
        messages.append(
            {
                "id": item.id,
                "message": item.message,
                "status": "answered" if answered else "waiting",
                "reply": item.draft_reply if answered else None,
            }
        )
    return messages