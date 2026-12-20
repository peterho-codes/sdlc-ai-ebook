"""Domain and application exception hierarchy."""


class DomainError(Exception):
    """Base class for expected domain rule violations."""


class NotFoundError(DomainError):
    """Raised when a requested event or registration does not exist."""


class InvalidStateTransitionError(DomainError):
    """Raised when an operation violates event or registration lifecycle rules."""


class DuplicateRegistrationError(DomainError):
    """Raised when an email already holds an active registration for an event."""


class ValidationError(DomainError):
    """Raised when domain invariants (such as positive capacity) fail."""


class AuthenticationError(DomainError):
    """Raised when an API key is missing or invalid."""


class ForbiddenError(DomainError):
    """Raised when an authenticated caller lacks permission for an action."""
