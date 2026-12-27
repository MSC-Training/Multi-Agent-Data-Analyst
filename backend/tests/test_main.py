
import pytest
from fastapi.testclient import TestClient

from backend.app import main


def test_lifespan_opens_and_closes_database_pool(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Open the database pool on startup and close it on shutdown."""
    events: list[str] = []

    monkeypatch.setattr(main, "open_pool", lambda: events.append("open"))
    monkeypatch.setattr(main, "close_pool", lambda: events.append("close"))

    with TestClient(main.app):
        assert events == ["open"]

    assert events == ["open", "close"]


def test_lifespan_closes_pool_after_application_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Close the database pool when application execution fails."""
    events: list[str] = []

    monkeypatch.setattr(main, "open_pool", lambda: events.append("open"))
    monkeypatch.setattr(main, "close_pool", lambda: events.append("close"))

    with pytest.raises(RuntimeError, match="Application failed."):
        with TestClient(main.app):
            assert events == ["open"]
            raise RuntimeError("Application failed.")

    assert events == ["open", "close"]
