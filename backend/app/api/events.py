from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_booking_service,
    get_current_user,
    get_db,
    get_event_service,
    require_admin,
)
from app.schemas.booking import BookingResponse, BookRequest
from app.services.booking_service import BookingService

from app.models.user import User
from app.schemas.event import (
    AddSeatsRequest,
    EventCreate,
    EventResponse,
    EventSearchFilters,
    EventUpdate,
)
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_event(
    data: EventCreate,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
    db: Session = Depends(get_db),
):
    event = service.create_event(data)
    db.commit()
    return EventResponse.model_validate(event)


@router.get("", response_model=list[EventResponse])
def list_events(
    _user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    events = service.list_upcoming_events()
    return [EventResponse.model_validate(event) for event in events]


@router.get("/search", response_model=list[EventResponse])
def search_events(
    filters: Annotated[EventSearchFilters, Query()],
    _user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    events = service.search_events(filters)
    return [EventResponse.model_validate(event) for event in events]


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    data: EventUpdate,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
    db: Session = Depends(get_db),
):
    event = service.update_event(event_id, data)
    db.commit()
    return EventResponse.model_validate(event)

@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
    db: Session = Depends(get_db),
):
    service.delete_event(event_id)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats(
    event_id: int,
    data: AddSeatsRequest,
    _admin: User = Depends(require_admin),
    service: EventService = Depends(get_event_service),
    db: Session = Depends(get_db),
):
    event = service.add_seats(event_id, data.seats)
    db.commit()
    return EventResponse.model_validate(event)

@router.post(
    "/{event_id}/book",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED,
)
def book_tickets(
    event_id: int,
    data: BookRequest,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
    db: Session = Depends(get_db),
):
    booking = service.book_tickets(current_user.id, event_id, data.tickets)
    db.commit()
    return BookingResponse.model_validate(booking)
    
@router.get("/{event_id}", response_model=EventResponse)
def get_event(
    event_id: int,
    _user: User = Depends(get_current_user),
    service: EventService = Depends(get_event_service),
):
    return EventResponse.model_validate(service.get_event(event_id))