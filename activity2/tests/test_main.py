from fastapi.testclient import TestClient

import main
from config import settings

client = TestClient(main.app)


def test_get_root_preserves_existing_response() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": settings.greeting}


def test_get_root_only_accepts_get() -> None:
    response = client.post("/")

    assert response.status_code == 405


def test_get_root_returns_500_when_response_building_fails(monkeypatch) -> None:
    def raise_error(_: str) -> dict[str, str]:
        raise RuntimeError("simulated failure")

    monkeypatch.setattr(main, "build_message_response", raise_error)

    response = client.get("/")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error"}
