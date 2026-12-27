
import pytest
from langchain_groq import ChatGroq

from backend.app.core import llm


def test_get_chat_model_returns_chat_groq():
    """Test that the model factory returns a ChatGroq instance."""
    model = llm.get_chat_model()

    assert isinstance(model, ChatGroq)


def test_get_chat_model_raises_error_without_api_key(monkeypatch):
    """Test that model creation fails when the API key is missing."""
    monkeypatch.setattr(llm.settings, "GROQ_API_KEY", None)

    with pytest.raises(ValueError, match="GROQ_API_KEY is missing"):
        llm.get_chat_model()


@pytest.mark.integration
def test_groq_model_connection():
    """Test the actual connection to the Groq API."""
    model = llm.get_chat_model()

    response = model.invoke(
        "Reply with exactly: Groq connection successful."
    )

    assert response.content
    assert "Groq connection successful" in response.content
