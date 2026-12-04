"""Repository interface and its in-memory implementation."""

from __future__ import annotations

from typing import Protocol

from .exceptions import TicketNotFoundError
from .models import Ticket


class TicketRepository(Protocol):
    """Storage boundary for tickets.

    ``get`` raises ``TicketNotFoundError`` instead of returning ``None`` so
    callers cannot forget to handle a missing ticket.
    """

    def add(self, ticket: Ticket) -> Ticket: ...

    def get(self, ticket_id: str) -> Ticket: ...

    def list(self) -> list[Ticket]: ...

    def save(self, ticket: Ticket) -> Ticket: ...


class InMemoryTicketRepository:
    """Dictionary-backed repository for tests and local use."""

    def __init__(self) -> None:
        self._tickets: dict[str, Ticket] = {}

    def add(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        return ticket

    def get(self, ticket_id: str) -> Ticket:
        ticket = self._tickets.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(f"Ticket {ticket_id} not found")
        return ticket

    def list(self) -> list[Ticket]:
        return list(self._tickets.values())

    def save(self, ticket: Ticket) -> Ticket:
        self._tickets[ticket.id] = ticket
        return ticket
