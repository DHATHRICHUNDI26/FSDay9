from ticket_service.exceptions import (
    InvalidStatusTransitionError,
    TicketNotFoundError,
    TicketValidationError,
)
from ticket_service.models import TicketStatus


def test_validation_error_is_a_value_error() -> None:
    assert issubclass(TicketValidationError, ValueError)


def test_not_found_error_is_a_lookup_error() -> None:
    assert issubclass(TicketNotFoundError, LookupError)


def test_invalid_transition_error_exposes_context() -> None:
    allowed = frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CLOSED})

    error = InvalidStatusTransitionError(
        "abc123", TicketStatus.OPEN, TicketStatus.RESOLVED, allowed
    )

    assert isinstance(error, TicketValidationError)
    assert error.ticket_id == "abc123"
    assert error.current is TicketStatus.OPEN
    assert error.requested is TicketStatus.RESOLVED
    assert error.allowed == allowed
    assert str(error) == (
        "Cannot move ticket abc123 from 'open' to 'resolved'; "
        "allowed: closed, in_progress"
    )
