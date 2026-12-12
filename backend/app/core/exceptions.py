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