"""Ticket service functions: create, read, list/filter, and status updates."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from uuid import uuid4

from .exceptions import InvalidStatusTransitionError, TicketValidationError
from .models import Priority, Ticket, TicketStatus
from .repository import TicketRepository

TITLE_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 2000

ALLOWED_TRANSITIONS: dict[TicketStatus, frozenset[TicketStatus]] = {
    TicketStatus.OPEN: frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CLOSED}),
    TicketStatus.IN_PROGRESS: frozenset({TicketStatus.RESOLVED, TicketStatus.OPEN}),
    TicketStatus.RESOLVED: frozenset({TicketStatus.CLOSED, TicketStatus.OPEN}),
    TicketStatus.CLOSED: frozenset(),
}


def _utcnow() -> datetime:
    return datetime.now(UTC)


def _validated_text(
    value: str,
    field: str,
    max_length: int,
    *,
    allow_empty: bool = False,
) -> str:
    if not isinstance(value, str):
        raise TicketValidationError(f"{field} must be a string")
    cleaned = value.strip()
    if not cleaned and not allow_empty:
        raise TicketValidationError(f"{field} must not be empty")
    if len(cleaned) > max_length:
        raise TicketValidationError(
            f"{field} must be at most {max_length} characters"
        )
    return cleaned


def _validated_assignee(assignee: str | None) -> str | None:
    if assignee is None:
        return None
    if not isinstance(assignee, str):
        raise TicketValidationError("assignee must be a string or None")
    cleaned = assignee.strip()
    if not cleaned:
        raise TicketValidationError("assignee must not be empty")
    return cleaned


def _coerce_status(value: TicketStatus | str) -> TicketStatus:
    try:
        return TicketStatus(value)
    except ValueError as exc:
        allowed = ", ".join(status.value for status in TicketStatus)
        raise TicketValidationError(
            f"unknown status {value!r}; allowed: {allowed}"
        ) from exc


def _coerce_priority(value: Priority | str) -> Priority:
    try:
        return Priority(value)
    except ValueError as exc:
        allowed = ", ".join(priority.value for priority in Priority)
        raise TicketValidationError(
            f"unknown priority {value!r}; allowed: {allowed}"
        ) from exc


def create_ticket(
    repo: TicketRepository,
    *,
    title: str,
    description: str = "",
    priority: Priority | str = Priority.MEDIUM,
    assignee: str | None = None,
) -> Ticket:
    """Validate input and store a new ticket in the OPEN state."""
    validated_title = _validated_text(title, "title", TITLE_MAX_LENGTH)
    validated_description = _validated_text(
        description,
        "description",
        DESCRIPTION_MAX_LENGTH,
        allow_empty=True,
    )
    validated_assignee = _validated_assignee(assignee)
    validated_priority = _coerce_priority(priority)

    now = _utcnow()
    ticket = Ticket(
        id=uuid4().hex,
        title=validated_title,
        created_at=now,
        updated_at=now,
        description=validated_description,
        priority=validated_priority,
        assignee=validated_assignee,
    )
    return repo.add(ticket)


def get_ticket(repo: TicketRepository, ticket_id: str) -> Ticket:
    """Return a single ticket, raising ``TicketNotFoundError`` when absent."""
    return repo.get(ticket_id)


def list_tickets(
    repo: TicketRepository,
    *,
    status: TicketStatus | str | None = None,
    priority: Priority | str | None = None,
    assignee: str | None = None,
    query: str | None = None,
) -> list[Ticket]:
    """Return tickets matching all supplied filters, newest first."""
    status_filter = None if status is None else _coerce_status(status)
    priority_filter = None if priority is None else _coerce_priority(priority)
    assignee_filter = _validated_assignee(assignee)
    query_filter = query.strip().casefold() if query is not None else ""

    tickets = [
        ticket
        for ticket in repo.list()
        if (status_filter is None or ticket.status == status_filter)
        and (priority_filter is None or ticket.priority == priority_filter)
        and (assignee_filter is None or ticket.assignee == assignee_filter)
        and (
            not query_filter
            or query_filter in ticket.title.casefold()
            or query_filter in ticket.description.casefold()
        )
    ]
    return sorted(
        tickets,
        key=lambda ticket: (ticket.created_at, ticket.id),
        reverse=True,
    )


def update_ticket_status(
    repo: TicketRepository,
    ticket_id: str,
    new_status: TicketStatus | str,
) -> Ticket:
    """Move a ticket along an allowed transition and save it."""
    ticket = repo.get(ticket_id)
    requested = _coerce_status(new_status)
    allowed = ALLOWED_TRANSITIONS[ticket.status]
    if requested not in allowed:
        raise InvalidStatusTransitionError(ticket.id, ticket.status, requested, allowed)

    updated = replace(ticket, status=requested, updated_at=_utcnow())
    return repo.save(updated)
