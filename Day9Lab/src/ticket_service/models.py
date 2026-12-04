"""Ticket domain model."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class TicketStatus(StrEnum):
    """Lifecycle states a ticket can be in."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class Priority(StrEnum):
    """Relative urgency of a ticket."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True, slots=True)
class Ticket:
    """An immutable ticket record.

    Timestamps are timezone-aware UTC values supplied by the service layer.
    """

    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    description: str = ""
    status: TicketStatus = TicketStatus.OPEN
    priority: Priority = Priority.MEDIUM
    assignee: str | None = None
