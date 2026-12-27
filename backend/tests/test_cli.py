import pytest

from backend.app import cli


def test_main_opens_pool_before_agent_and_closes_after_exit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Open the pool before agent work and close it when the CLI exits."""
    events: list[str] = []
    answers = iter(["How many customers are in the database?", "exit"])

    def create_agent() -> object:
        assert events == ["open"]
        events.append("create_agent")
        return object()

    def run_agent(agent: object, question: str) -> str:
        assert question == "How many customers are in the database?"
        events.append("run_agent")
        return "Database query succeeded."

    monkeypatch.setattr(cli, "open_pool", lambda: events.append("open"))
    monkeypatch.setattr(cli, "close_pool", lambda: events.append("close"))
    monkeypatch.setattr(cli, "create_data_analyst_agent", create_agent)
    monkeypatch.setattr(cli, "run_agent", run_agent)
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    cli.main()

    assert events == ["open", "create_agent", "run_agent", "close"]


def test_main_closes_pool_when_agent_initialization_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Close the pool even if agent initialization raises an exception."""
    events: list[str] = []

    def create_agent() -> object:
        events.append("create_agent")
        raise RuntimeError("Agent initialization failed.")

    monkeypatch.setattr(cli, "open_pool", lambda: events.append("open"))
    monkeypatch.setattr(cli, "close_pool", lambda: events.append("close"))
    monkeypatch.setattr(cli, "create_data_analyst_agent", create_agent)

    with pytest.raises(RuntimeError, match="Agent initialization failed"):
        cli.main()

    assert events == ["open", "create_agent", "close"]
