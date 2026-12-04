import pytest

from utils import (
    UtilityError,
    build_message_response,
    get_env_bool,
    get_env_int,
)


def test_build_message_response_returns_payload() -> None:
    assert build_message_response("Hello") == {"message": "Hello"}


def test_build_message_response_rejects_blank_message() -> None:
    with pytest.raises(UtilityError):
        build_message_response("   ")


def test_get_env_bool_parses_common_values(monkeypatch) -> None:
    monkeypatch.setenv("TEST_FLAG", "yes")

    assert get_env_bool("TEST_FLAG", False) is True


def test_get_env_int_rejects_invalid_value(monkeypatch) -> None:
    monkeypatch.setenv("TEST_PORT", "not-a-number")

    with pytest.raises(UtilityError):
        get_env_int("TEST_PORT", 8000)
