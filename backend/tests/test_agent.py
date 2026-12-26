
from unittest.mock import MagicMock

from backend.app.agents import agent as agent_module


def test_create_data_analyst_agent(monkeypatch):
    """Test that the agent is created with the configured model and database tools."""

    mock_model = MagicMock()
    mock_agent = MagicMock()
    captured = {}

    def fake_create_agent(**kwargs):
        captured.update(kwargs)
        return mock_agent

    monkeypatch.setattr(agent_module, "get_chat_model", lambda: mock_model)
    monkeypatch.setattr(agent_module, "create_agent", fake_create_agent)

    result = agent_module.create_data_analyst_agent()

    assert result is mock_agent
    assert captured["model"] is mock_model
    assert captured["tools"] == [
        agent_module.get_database_schema,
        agent_module.run_sql_query,
    ]
    assert captured["system_prompt"] == agent_module.SYSTEM_PROMPT
    assert captured["name"] == "data_analyst_agent"
