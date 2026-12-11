class EmailAlreadyRegisteredError(Exception):
    """Raised when registering with an email that already exists."""


class InvalidTokenError(Exception):
    """Raised when an access token is expired, tampered with or malformed."""


class InvalidCredentialsError(Exception):
    """Raised when an email/password pair does not match a user."""