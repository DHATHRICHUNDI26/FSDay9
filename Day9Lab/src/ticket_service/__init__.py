"""Ticket-domain service package."""

from .exceptions import (
    InvalidStatusTransitionError,
    TicketError,
    TicketNotFoundError,
    TicketValidationError,
)
from .models import Priority, Ticket, TicketStatus
from .repository import InMemoryTicketRepository, TicketRepository
from .service import (
    ALLOWED_TRANSITIONS,
    create_ticket,
    get_ticket,
    list_tickets,
    update_ticket_status,
)

__version__ = "0.1.0"

__all__ = [
    "ALLOWED_TRANSITIONS",
    "InMemoryTicketRepository",
    "InvalidStatusTransitionError",
    "Priority",
    "Ticket",
    "TicketError",
    "TicketNotFoundError",
    "TicketRepository",
    "TicketStatus",
    "TicketValidationError",
    "create_ticket",
    "get_ticket",
    "list_tickets",
    "update_ticket_status",
]
