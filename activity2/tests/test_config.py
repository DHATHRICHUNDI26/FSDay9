import pytest

from config import ConfigurationError, Settings, load_settings


def test_default_settings_are_valid() -> None:
    config = Settings()

    assert config.app_name
    assert 1 <= config.port <= 65535


def test_settings_read_environment(monkeypatch) -> None:
    monkeypatch.setenv("APP_GREETING", "Hello from tests")
    monkeypatch.setenv("APP_PORT", "9000")

    config = Settings()

    assert config.greeting == "Hello from tests"
    assert config.port == 9000


def test_invalid_port_is_rejected() -> None:
    with pytest.raises(ConfigurationError):
        Settings(port=70000)


def test_invalid_boolean_environment_is_rejected(monkeypatch) -> None:
    monkeypatch.setenv("APP_DEBUG", "maybe")

    with pytest.raises(ConfigurationError):
        load_settings()
