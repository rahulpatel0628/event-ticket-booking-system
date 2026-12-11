class EmailAlreadyRegisteredError(Exception):
    """Raised when registering with an email that already exists."""


class InvalidTokenError(Exception):
    """Raised when an access token is expired, tampered with or malformed."""