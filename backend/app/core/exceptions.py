class EmailAlreadyRegisteredError(Exception):
    """Raised when registering with an email that already exists."""


class InvalidTokenError(Exception):
    """Raised when an access token is expired, tampered with or malformed."""


class InvalidCredentialsError(Exception):
    """Raised when an email/password pair does not match a user."""


class PermissionDeniedError(Exception):
    """Raised when an authenticated user is not allowed to do something."""


class EventCodeAlreadyExistsError(Exception):
    """Raised when creating or updating an event with a code already in use."""

class EventNotFoundError(Exception):
    """Raised when an event id does not exist."""

class InvalidTicketCountError(Exception):
    """Raised when the ticket quantity is not a whole number of at least 1."""


class EventAlreadyStartedError(Exception):
    """Raised when booking an event that has already started."""


class InsufficientSeatsError(Exception):
    """Raised when an event does not have enough available seats."""

class BookingNotFoundError(Exception):
    """Raised when a booking id does not exist."""


class NotBookingOwnerError(Exception):
    """Raised when a user tries to act on another user's booking."""


class BookingAlreadyCancelledError(Exception):
    """Raised when cancelling a booking that is already cancelled."""


class CancellationNotAllowedError(Exception):
    """Raised when cancelling a booking after the event has started."""

class EventHasBookingsError(Exception):
    """Raised when deleting an event that has bookings."""