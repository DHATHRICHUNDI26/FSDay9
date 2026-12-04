"""Centralised application configuration."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Final

from utils import UtilityError, get_env_bool, get_env_int, get_env_str

VALID_ENVIRONMENTS: Final[frozenset[str]] = frozenset(
    {"development", "testing", "production"}
)
VALID_LOG_LEVELS: Final[frozenset[str]] = frozenset(
    {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
)


class ConfigurationError(ValueError):
    """Raised when application configuration is invalid."""


@dataclass(frozen=True, slots=True)
class Settings:
    """Environment-driven application settings."""

    app_name: str = field(
        default_factory=lambda: get_env_str("APP_NAME", "Activity 2 API")
    )
    app_version: str = field(
        default_factory=lambda: get_env_str("APP_VERSION", "0.1.0")
    )
    environment: str = field(
        default_factory=lambda: get_env_str("APP_ENV", "development").lower()
    )
    debug: bool = field(
        default_factory=lambda: get_env_bool("APP_DEBUG", False)
    )
    host: str = field(
        default_factory=lambda: get_env_str("APP_HOST", "127.0.0.1")
    )
    port: int = field(
        default_factory=lambda: get_env_int("APP_PORT", 8000)
    )
    log_level: str = field(
        default_factory=lambda: get_env_str("APP_LOG_LEVEL", "INFO").upper()
    )
    greeting: str = field(
        default_factory=lambda: get_env_str("APP_GREETING", "Hello, World!")
    )

    def __post_init__(self) -> None:
        if not self.app_name.strip():
            raise ConfigurationError("app_name cannot be empty.")
        if self.environment not in VALID_ENVIRONMENTS:
            raise ConfigurationError(
                f"environment must be one of {sorted(VALID_ENVIRONMENTS)}."
            )
        if not 1 <= self.port <= 65535:
            raise ConfigurationError("port must be between 1 and 65535.")
        if self.log_level not in VALID_LOG_LEVELS:
            raise ConfigurationError(
                f"log_level must be one of {sorted(VALID_LOG_LEVELS)}."
            )
        if not self.greeting.strip():
            raise ConfigurationError("greeting cannot be empty.")


def load_settings() -> Settings:
    """Create settings, converting parsing failures into ConfigurationError."""
    try:
        return Settings()
    except UtilityError as exc:
        raise ConfigurationError(str(exc)) from exc


settings: Final[Settings] = load_settings()
