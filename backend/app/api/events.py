from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, get_event_service, require_admin
from app.models.user import User
from app.schemas.event import EventCreate, EventResponse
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