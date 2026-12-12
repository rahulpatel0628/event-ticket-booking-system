from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    EmailAlreadyRegisteredError,
    EventNotFoundError,
    EventCodeAlreadyExistsError,
    InvalidCredentialsError,
    InvalidTokenError,
    PermissionDeniedError,
    EventAlreadyStartedError,
    InsufficientSeatsError,
    InvalidTicketCountError,
    BookingAlreadyCancelledError, BookingNotFoundError, CancellationNotAllowedError, NotBookingOwnerError,
    EventHasBookingsError
)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(EmailAlreadyRegisteredError)
    async def handle_email_already_registered(
        request: Request, exc: EmailAlreadyRegisteredError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Email already registered"},
        )

    @app.exception_handler(InvalidCredentialsError)
    async def handle_invalid_credentials(
        request: Request, exc: InvalidCredentialsError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": "Invalid email or password"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(InvalidTokenError)
    async def handle_invalid_token(
        request: Request, exc: InvalidTokenError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": "Invalid or expired token"},
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.exception_handler(PermissionDeniedError)
    async def handle_permission_denied(
        request: Request, exc: PermissionDeniedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "Admin privileges required"},
        )
    
    @app.exception_handler(EventCodeAlreadyExistsError)
    async def handle_event_code_exists(
        request: Request, exc: EventCodeAlreadyExistsError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Event code already exists"},
        )
        
    @app.exception_handler(EventNotFoundError)
    async def handle_event_not_found(
        request: Request, exc: EventNotFoundError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": "Event not found"},
        )
    @app.exception_handler(InsufficientSeatsError)
    async def handle_insufficient_seats(
        request: Request, exc: InsufficientSeatsError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Not enough seats available"},
        )

    @app.exception_handler(EventAlreadyStartedError)
    async def handle_event_already_started(
        request: Request, exc: EventAlreadyStartedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Event has already started"},
        )

    @app.exception_handler(InvalidTicketCountError)
    async def handle_invalid_ticket_count(
        request: Request, exc: InvalidTicketCountError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Ticket count must be a whole number of at least 1"},
        )
    @app.exception_handler(BookingNotFoundError)
    async def handle_booking_not_found(
        request: Request, exc: BookingNotFoundError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": "Booking not found"},
        )

    @app.exception_handler(NotBookingOwnerError)
    async def handle_not_booking_owner(
        request: Request, exc: NotBookingOwnerError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "You can only cancel your own bookings"},
        )

    @app.exception_handler(BookingAlreadyCancelledError)
    async def handle_booking_already_cancelled(
        request: Request, exc: BookingAlreadyCancelledError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Booking already cancelled"},
        )

    @app.exception_handler(CancellationNotAllowedError)
    async def handle_cancellation_not_allowed(
        request: Request, exc: CancellationNotAllowedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "detail": "Cancellation is not allowed after the event has started"
            },
        )

    @app.exception_handler(EventHasBookingsError)
    async def handle_event_has_bookings(
        request: Request, exc: EventHasBookingsError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Event has bookings and cannot be deleted"},
        )