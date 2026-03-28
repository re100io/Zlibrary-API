"""Custom exceptions for Zlibrary API."""


class ZlibraryError(Exception):
    """Base exception for Zlibrary API errors."""
    pass


class AuthenticationError(ZlibraryError):
    """Raised when authentication fails or user is not logged in."""
    pass


class APIError(ZlibraryError):
    """Raised when API returns an error response."""

    def __init__(self, message: str, response: dict = None):
        super().__init__(message)
        self.message = message
        self.response = response
