from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class BookRequest(BaseModel):
    tickets: int = Field(ge=1, le=10)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    unit_price_at_booking: Decimal
    total_price: Decimal
    status: str
    booking_datetime: datetime

class EventSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime


class BookingDetailResponse(BookingResponse):
    event: EventSummary