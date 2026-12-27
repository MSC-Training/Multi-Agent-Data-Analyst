import pytest

from backend.app.core.llm import get_chat_model
from backend.app.tools.database_tools import (
    get_database_schema,
    run_sql_query,
)

pytestmark = pytest.mark.integration

def test_groq_selects_schema_tool() -> None:
    """Test that Groq selects the schema tool for a schema question."""
    model = get_chat_model().bind_tools([get_database_schema, run_sql_query])

    response = model.invoke(
        "What tables and columns are available in the database? "
        "Use the get_database_schema tool."
    )

    assert response.tool_calls
    assert response.tool_calls[0]["name"] == "get_database_schema"


def test_groq_selects_sql_query_tool() -> None:
    """Test that Groq selects the SQL query tool for a data question."""
    model = get_chat_model().bind_tools([get_database_schema, run_sql_query])

    response = model.invoke(
        "Execute this exact SQL query using run_sql_query: "
        "SELECT COUNT(*) AS customer_count FROM customers. "
        "Do not inspect schema; the query is already provided."
    )

    assert response.tool_calls
    assert response.tool_calls[0]["name"] == "run_sql_query"

    arguments = response.tool_calls[0]["args"]
    assert "SELECT" in arguments["query"].upper()
