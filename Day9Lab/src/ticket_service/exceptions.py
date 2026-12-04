"""Domain exceptions for the ticket service."""

from __future__ import annotations

from .models import TicketStatus


class TicketError(Exception):
    """Base class for all ticket-domain errors."""


class TicketValidationError(TicketError, ValueError):
    """Raised when ticket input violates a domain rule."""


class TicketNotFoundError(TicketError, LookupError):
    """Raised when a ticket id does not exist in the repository."""


class InvalidStatusTransitionError(TicketValidationError):
    """Raised when a status change is not allowed by the workflow."""

    def __init__(
        self,
        ticket_id: str,
        current: TicketStatus,
        requested: TicketStatus,
        allowed: frozenset[TicketStatus],
    ) -> None:
        self.ticket_id = ticket_id
        self.current = current
        self.requested = requested
        self.allowed = allowed
        allowed_text = ", ".join(sorted(status.value for status in allowed)) or "none"
        super().__init__(
            f"Cannot move ticket {ticket_id} from '{current.value}' "
            f"to '{requested.value}'; allowed: {allowed_text}"
        )
