from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_booking_service, get_current_user, get_db

from app.models.user import User
from app.schemas.booking import BookingDetailResponse
from app.services.booking_service import BookingService

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


@router.get("/me", response_model=list[BookingDetailResponse])
def list_my_bookings(
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    bookings = service.list_my_bookings(current_user.id)
    return [BookingDetailResponse.model_validate(b) for b in bookings]

@router.post("/{booking_id}/cancel", response_model=BookingDetailResponse)
def cancel_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
    db: Session = Depends(get_db),
):
    booking = service.cancel_booking(current_user.id, booking_id)
    db.commit()
    return BookingDetailResponse.model_validate(booking)