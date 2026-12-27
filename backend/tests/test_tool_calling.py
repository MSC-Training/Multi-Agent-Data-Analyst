import pytest

from langchain.tools import tool
from backend.app.core.llm import get_chat_model

pytestmark = pytest.mark.integration

@tool
def get_customer_count() -> str:
    """Get the total number of customers in the database."""
    return "There are 91 customers."


def test_groq_model_can_call_tools():
    """Test that Groq can select and request a registered tool."""
    model = get_chat_model().bind_tools([get_customer_count])

    response = model.invoke(
        "How many customers are in the database? "
        "You must use the get_customer_count tool."
    )

    assert response.tool_calls
    assert response.tool_calls[0]["name"] == "get_customer_count"
