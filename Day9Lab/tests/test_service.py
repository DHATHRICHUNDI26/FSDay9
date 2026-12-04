from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from itertools import count

import pytest

import ticket_service.service as service
from ticket_service import (
    ALLOWED_TRANSITIONS,
    InMemoryTicketRepository,
    InvalidStatusTransitionError,
    Priority,
    TicketNotFoundError,
    TicketStatus,
    TicketValidationError,
    create_ticket,
    get_ticket,
    list_tickets,
    update_ticket_status,
)

INVALID_TRANSITIONS = [
    (current, requested)
    for current in TicketStatus
    for requested in TicketStatus
    if requested not in ALLOWED_TRANSITIONS[current]
]


@pytest.fixture
def repo() -> InMemoryTicketRepository:
    return InMemoryTicketRepository()


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    base = datetime(2026, 1, 1, tzinfo=UTC)
    ticks = count()
    monkeypatch.setattr(
        service,
        "_utcnow",
        lambda: base + timedelta(minutes=next(ticks)),
    )
    yield


# --- create ---------------------------------------------------------------


def test_create_ticket_defaults(repo: InMemoryTicketRepository, clock: None) -> None:
    ticket = create_ticket(repo, title="Printer is broken")

    assert get_ticket(repo, ticket.id) == ticket
    assert len(ticket.id) == 32
    assert ticket.title == "Printer is broken"
    assert ticket.description == ""
    assert ticket.status is TicketStatus.OPEN
    assert ticket.priority is Priority.MEDIUM
    assert ticket.assignee is None
    assert ticket.created_at == ticket.updated_at
    assert ticket.created_at.tzinfo is UTC


def test_create_ticket_strips_text_and_accepts_options(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(
        repo,
        title="  Printing fails  ",
        description="  Paper jam on tray 2  ",
        priority="high",
        assignee="  ada  ",
    )

    assert ticket.title == "Printing fails"
    assert ticket.description == "Paper jam on tray 2"
    assert ticket.priority is Priority.HIGH
    assert ticket.assignee == "ada"


@pytest.mark.parametrize("title", ["", "   "])
def test_create_ticket_rejects_empty_title(
    repo: InMemoryTicketRepository, clock: None, title: str
) -> None:
    with pytest.raises(TicketValidationError, match="title must not be empty"):
        create_ticket(repo, title=title)


def test_create_ticket_rejects_too_long_title(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="at most 200 characters"):
        create_ticket(repo, title="x" * 201)


def test_create_ticket_rejects_too_long_description(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="at most 2000 characters"):
        create_ticket(repo, title="Valid", description="x" * 2001)


def test_create_ticket_rejects_empty_assignee(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="assignee must not be empty"):
        create_ticket(repo, title="Valid", assignee="   ")


def test_create_ticket_rejects_unknown_priority(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="unknown priority 'urgent'"):
        create_ticket(repo, title="Valid", priority="urgent")


# --- list / filter --------------------------------------------------------


def test_list_tickets_returns_newest_first(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    first = create_ticket(repo, title="First")
    second = create_ticket(repo, title="Second")
    third = create_ticket(repo, title="Third")

    assert [ticket.id for ticket in list_tickets(repo)] == [
        third.id,
        second.id,
        first.id,
    ]


def test_list_tickets_filters_by_status(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    started = create_ticket(repo, title="Started")
    update_ticket_status(repo, started.id, TicketStatus.IN_PROGRESS)
    create_ticket(repo, title="Still open")

    assert [ticket.id for ticket in list_tickets(repo, status="in_progress")] == [
        started.id
    ]


def test_list_tickets_filters_by_priority_and_assignee(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    high = create_ticket(repo, title="High", priority=Priority.HIGH, assignee="ada")
    low = create_ticket(repo, title="Low", priority=Priority.LOW, assignee="ada")
    other = create_ticket(
        repo, title="High other", priority=Priority.HIGH, assignee="grace"
    )

    assert {ticket.id for ticket in list_tickets(repo, priority="high")} == {
        high.id,
        other.id,
    }
    assert {ticket.id for ticket in list_tickets(repo, assignee="ada")} == {
        high.id,
        low.id,
    }


def test_list_tickets_query_matches_title_and_description(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    title_match = create_ticket(repo, title="Printer JAM")
    description_match = create_ticket(
        repo, title="Network down", description="affected printer queue"
    )
    create_ticket(repo, title="Unrelated")

    results = {ticket.id for ticket in list_tickets(repo, query="Printer")}

    assert results == {title_match.id, description_match.id}


def test_list_tickets_combines_filters(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    match = create_ticket(
        repo, title="Printer jam", priority=Priority.HIGH, assignee="ada"
    )
    create_ticket(repo, title="Printer jam", priority=Priority.LOW, assignee="ada")
    create_ticket(repo, title="Badge broken", priority=Priority.HIGH, assignee="ada")

    results = list_tickets(repo, priority="high", assignee="ada", query="printer")

    assert [ticket.id for ticket in results] == [match.id]


def test_list_tickets_rejects_unknown_status(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="unknown status 'pending'"):
        list_tickets(repo, status="pending")


# --- status updates -------------------------------------------------------


@pytest.mark.parametrize(
    ("current", "requested"),
    [
        (current, requested)
        for current, allowed in ALLOWED_TRANSITIONS.items()
        for requested in sorted(allowed)
    ],
)
def test_update_ticket_status_allows_configured_transitions(
    repo: InMemoryTicketRepository,
    clock: None,
    current: TicketStatus,
    requested: TicketStatus,
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")
    repo.save(replace(ticket, status=current))

    updated = update_ticket_status(repo, ticket.id, requested)

    assert updated.status is requested
    assert updated.updated_at > updated.created_at
    assert get_ticket(repo, ticket.id) == updated


@pytest.mark.parametrize(("current", "requested"), INVALID_TRANSITIONS)
def test_update_ticket_status_rejects_invalid_transitions(
    repo: InMemoryTicketRepository,
    clock: None,
    current: TicketStatus,
    requested: TicketStatus,
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")
    repo.save(replace(ticket, status=current))

    with pytest.raises(InvalidStatusTransitionError) as excinfo:
        update_ticket_status(repo, ticket.id, requested)

    error = excinfo.value
    assert error.ticket_id == ticket.id
    assert error.current is current
    assert error.requested is requested
    assert error.allowed == ALLOWED_TRANSITIONS[current]
    assert get_ticket(repo, ticket.id).status is current


def test_closed_ticket_reports_no_allowed_transitions(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")
    repo.save(replace(ticket, status=TicketStatus.CLOSED))

    with pytest.raises(InvalidStatusTransitionError, match="allowed: none"):
        update_ticket_status(repo, ticket.id, TicketStatus.OPEN)


def test_update_ticket_status_accepts_string_values(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")

    updated = update_ticket_status(repo, ticket.id, "in_progress")

    assert updated.status is TicketStatus.IN_PROGRESS


def test_update_ticket_status_rejects_unknown_status(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")

    with pytest.raises(TicketValidationError, match="unknown status 'pending'"):
        update_ticket_status(repo, ticket.id, "pending")


def test_update_ticket_status_missing_ticket_raises(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketNotFoundError):
        update_ticket_status(repo, "missing", TicketStatus.IN_PROGRESS)


def test_get_ticket_missing_raises(repo: InMemoryTicketRepository) -> None:
    with pytest.raises(TicketNotFoundError):
        get_ticket(repo, "missing")


# --- additional coverage --------------------------------------------------


def test_create_ticket_generates_unique_ids(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ids = {create_ticket(repo, title=f"Ticket {index}").id for index in range(5)}

    assert len(ids) == 5


def test_create_ticket_normalizes_blank_description(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(repo, title="Valid", description="   ")

    assert ticket.description == ""


def test_create_ticket_rejects_non_string_title(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="title must be a string"):
        create_ticket(repo, title=123)  # type: ignore[arg-type]


def test_list_tickets_empty_repository_returns_empty_list(
    repo: InMemoryTicketRepository,
) -> None:
    assert list_tickets(repo) == []


def test_list_tickets_returns_a_snapshot(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    create_ticket(repo, title="First")

    snapshot = list_tickets(repo)
    create_ticket(repo, title="Second")

    assert [ticket.title for ticket in snapshot] == ["First"]


def test_list_tickets_ignores_blank_query(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    create_ticket(repo, title="First")
    create_ticket(repo, title="Second")

    assert len(list_tickets(repo, query="   ")) == 2


def test_list_tickets_query_without_match_returns_empty_list(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    create_ticket(repo, title="Printer is broken")

    assert list_tickets(repo, query="badge") == []


def test_list_tickets_accepts_status_enum(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    started = create_ticket(repo, title="Started")
    update_ticket_status(repo, started.id, TicketStatus.IN_PROGRESS)
    create_ticket(repo, title="Still open")

    results = list_tickets(repo, status=TicketStatus.IN_PROGRESS)

    assert [ticket.id for ticket in results] == [started.id]


def test_list_tickets_rejects_unknown_priority(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    with pytest.raises(TicketValidationError, match="unknown priority 'urgent'"):
        list_tickets(repo, priority="urgent")


def test_update_ticket_status_returns_a_new_instance(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")

    updated = update_ticket_status(repo, ticket.id, TicketStatus.IN_PROGRESS)

    assert updated is not ticket
    assert ticket.status is TicketStatus.OPEN
    assert ticket.updated_at == ticket.created_at
    assert updated.updated_at > ticket.updated_at


def test_invalid_transition_leaves_ticket_unchanged(
    repo: InMemoryTicketRepository, clock: None
) -> None:
    ticket = create_ticket(repo, title="Printer is broken")

    with pytest.raises(
        InvalidStatusTransitionError,
        match="from 'open' to 'resolved'; allowed: closed, in_progress",
    ):
        update_ticket_status(repo, ticket.id, TicketStatus.RESOLVED)

    stored = get_ticket(repo, ticket.id)
    assert stored.status is TicketStatus.OPEN
    assert stored.updated_at == stored.created_at


def test_every_status_has_a_transition_rule() -> None:
    assert set(ALLOWED_TRANSITIONS) == set(TicketStatus)
    assert ALLOWED_TRANSITIONS[TicketStatus.CLOSED] == frozenset()
