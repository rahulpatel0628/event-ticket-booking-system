from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db
from app.repositories.user_repository import UserRepository
from app.schemas.user import RegisterRequest, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    service = AuthService(UserRepository(db))
    user = service.register(request.name, request.email, request.password)
    db.commit()
    return UserResponse.model_validate(user)