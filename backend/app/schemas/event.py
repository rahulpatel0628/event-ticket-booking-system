from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from typing import Annotated, Self

EventCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
EventName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Venue = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Category = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


class EventCreate(BaseModel):
    event_code: EventCode
    name: EventName
    venue: Venue
    category: Category
    event_datetime: AwareDatetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    available_seats: int = Field(ge=0)

class EventUpdate(BaseModel):
    event_code: EventCode
    name: EventName
    venue: Venue
    category: Category
    event_datetime: AwareDatetime
    ticket_price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_code: str
    name: str
    venue: str
    category: str
    event_datetime: datetime
    ticket_price: Decimal
    available_seats: int
    created_at: datetime
    updated_at: datetime

SearchText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Price = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]


class EventSearchFilters(BaseModel):
    name: SearchText | None = None
    venue: SearchText | None = None
    category: SearchText | None = None
    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None
    min_price: Price | None = None
    max_price: Price | None = None

    @model_validator(mode="after")
    def check_ranges(self) -> Self:
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must not be after date_to")
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price must not be greater than max_price")
        return self

class AddSeatsRequest(BaseModel):
    seats: int = Field(ge=1, le=100_000)