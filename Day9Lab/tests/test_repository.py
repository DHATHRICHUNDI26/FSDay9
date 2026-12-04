from dataclasses import replace
from datetime import UTC, datetime

import pytest

from ticket_service.exceptions import TicketNotFoundError
from ticket_service.models import Ticket, TicketStatus
from ticket_service.repository import InMemoryTicketRepository


def make_ticket(ticket_id: str = "t1") -> Ticket:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    return Ticket(id=ticket_id, title=f"Ticket {ticket_id}", created_at=now, updated_at=now)


@pytest.fixture
def repo() -> InMemoryTicketRepository:
    return InMemoryTicketRepository()


def test_add_and_get(repo: InMemoryTicketRepository) -> None:
    ticket = make_ticket()

    assert repo.add(ticket) is ticket
    assert repo.get("t1") == ticket


def test_get_missing_raises(repo: InMemoryTicketRepository) -> None:
    with pytest.raises(TicketNotFoundError, match="missing"):
        repo.get("missing")


def test_list_preserves_insertion_order(repo: InMemoryTicketRepository) -> None:
    first = make_ticket("t1")
    second = make_ticket("t2")
    repo.add(first)
    repo.add(second)

    assert repo.list() == [first, second]


def test_list_returns_an_isolated_copy(repo: InMemoryTicketRepository) -> None:
    repo.add(make_ticket())

    returned = repo.list()
    returned.clear()

    assert len(repo.list()) == 1


def test_save_replaces_existing_ticket(repo: InMemoryTicketRepository) -> None:
    ticket = repo.add(make_ticket())
    updated = replace(ticket, status=TicketStatus.CLOSED)

    assert repo.save(updated) is updated
    assert repo.get(ticket.id) == updated
    assert len(repo.list()) == 1
