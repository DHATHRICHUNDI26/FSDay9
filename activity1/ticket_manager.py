
import json
from dataclasses import dataclass, asdict
from pathlib import Path


# Custom exception for invalid ticket information
class TicketValidationError(ValueError):
    pass


# Custom exception for ticket file operations
class TicketStorageError(Exception):
    pass


# Task class
class Task:
    def __init__(self, title: str) -> None:
        self.title = title
        self.completed = False

    def mark_completed(self) -> None:
        self.completed = True


# Ticket dataclass
@dataclass
class Ticket:
    ticket_id: int
    title: str
    description: str
    status: str = "open"

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise TicketValidationError("Ticket title cannot be empty")

        if self.status not in {"open", "in_progress", "closed"}:
            raise TicketValidationError("Invalid ticket status")


# Save tickets to a JSON file
def save_tickets(tickets: list[Ticket], file_path: Path) -> None:
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)

        data = [asdict(ticket) for ticket in tickets]

        file_path.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )

    except (OSError, TypeError) as exc:
        raise TicketStorageError(
            f"Unable to save tickets: {exc}"
        ) from exc


# Load tickets from a JSON file
def load_tickets(file_path: Path) -> list[Ticket]:
    try:
        content = file_path.read_text(encoding="utf-8")
        data = json.loads(content)

        if not isinstance(data, list):
            raise TicketStorageError("Ticket data must be a list")

        return [Ticket(**item) for item in data]

    except FileNotFoundError:
        return []

    except PermissionError as exc:
        raise TicketStorageError(
            f"Permission denied: {exc}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise TicketStorageError(
            f"Invalid JSON file: {exc}"
        ) from exc

    except (OSError, TypeError, TicketValidationError) as exc:
        raise TicketStorageError(
            f"Unable to load tickets: {exc}"
        ) from exc
