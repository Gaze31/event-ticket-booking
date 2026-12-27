from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator

class EventCreate(BaseModel):
    code: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=200)
    venue: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=50)
    starts_at: datetime
    ticket_price: float = Field(ge=0)
    seats_available: int =Field(ge=0)

    @field_validator("starts_at")
    @classmethod
    def starts_at_to_navie_utc(cls, value:datetime) -> datetime:
        if value.tzinfo is None:
            return value
        return value.astimezone(timezone.utc).replace(tzinfo=None)

class EventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    ticket_price: float
    seats_available: int

    @field_serializer("starts_at")
    def starts_at_as_utc(self, value:datetime) -> str:
        return value.replace(tzinfo=timezone.utc).isoformat()    

class BookingCreate(BaseModel):
    event_id: int
    quantity: int = Field(ge=1, le=10)


class BookingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    quantity: int
    total_price: float
    status: str    

class BookingCancel(BaseModel):
    quantity: int | None = Field(default=None, ge=1)

class SupportMessageCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1, max_length=2000)
    booking_id: int | None = None


class SupportMessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int | None
    message: str
    status: str


class DraftItem(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    category: Literal["booking", "cancellation", "refund", "other"]
    draft_reply: str = Field(min_length=1, max_length=2000)


class DraftBatch(BaseModel):
    drafts: list[DraftItem] = Field(max_length=5)

class DraftRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    booking_id: int | None
    message: str
    category: str | None
    draft_reply: str | None


class ReplyApprove(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    reply: str = Field(min_length=1, max_length=2000)



class MyMessageRead(BaseModel):
    id: int
    message: str
    status: str
    reply: str | None