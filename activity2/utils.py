"""Reusable application utilities."""

from __future__ import annotations

import logging
import os

DEFAULT_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


class UtilityError(ValueError):
    """Raised when a utility receives invalid input or configuration."""


def get_env_str(name: str, default: str) -> str:
    """Return a stripped environment string, falling back to *default*."""
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    value = raw_value.strip()
    return value or default


def get_env_bool(name: str, default: bool) -> bool:
    """Parse a boolean environment variable."""
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    normalized = raw_value.strip().lower()

    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False

    raise UtilityError(
        f"{name} must be a boolean value, received {raw_value!r}."
    )


def get_env_int(name: str, default: int) -> int:
    """Parse an integer environment variable."""
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    try:
        return int(raw_value)
    except ValueError as exc:
        raise UtilityError(
            f"{name} must be an integer, received {raw_value!r}."
        ) from exc


def build_message_response(message: str) -> dict[str, str]:
    """Build the API message payload, rejecting blank messages."""
    cleaned_message = message.strip()

    if not cleaned_message:
        raise UtilityError("Message cannot be empty.")

    return {"message": cleaned_message}


def configure_logging(level: str = "INFO") -> None:
    """Configure application logging once."""
    logging.basicConfig(
        level=level.upper(),
        format=DEFAULT_LOG_FORMAT,
    )
