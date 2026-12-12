from app.core.exceptions import EmailAlreadyRegisteredError, InvalidCredentialsError
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from sqlalchemy.exc import IntegrityError

class AuthService:
    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def register(self, name: str, email: str, password: str) -> User:
        if self._users.get_by_email(email) is not None:
            raise EmailAlreadyRegisteredError(email)

        try:
            return self._users.create(
                name=name,
                email=email,
                password_hash=hash_password(password),
            )
        except IntegrityError as exc:
            raise EmailAlreadyRegisteredError(email) from exc

    def authenticate(self, email: str, password: str) -> User:
        user = self._users.get_by_email(email)

        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError()

        return user