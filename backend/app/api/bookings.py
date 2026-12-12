from fastapi import APIRouter, Depends

from app.api.dependencies import get_booking_service, get_current_user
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