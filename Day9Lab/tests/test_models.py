from dataclasses import FrozenInstanceError
from datetime import UTC, datetime

import pytest

from ticket_service.models import Priority, Ticket, TicketStatus


def make_ticket() -> Ticket:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    return Ticket(id="abc123", title="Printer is broken", created_at=now, updated_at=now)


def test_status_values() -> None:
    assert [status.value for status in TicketStatus] == [
        "open",
        "in_progress",
        "resolved",
        "closed",
    ]


def test_priority_values() -> None:
    assert [priority.value for priority in Priority] == ["low", "medium", "high"]


def test_ticket_defaults() -> None:
    ticket = make_ticket()

    assert ticket.status is TicketStatus.OPEN
    assert ticket.priority is Priority.MEDIUM
    assert ticket.description == ""
    assert ticket.assignee is None


def test_ticket_is_frozen() -> None:
    ticket = make_ticket()

    with pytest.raises(FrozenInstanceError):
        ticket.status = TicketStatus.CLOSED  # type: ignore[misc]
