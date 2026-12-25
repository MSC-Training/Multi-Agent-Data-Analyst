
from langchain_groq import ChatGroq

from .config import settings


def get_chat_model() -> ChatGroq:
    """Create and return the configured Groq chat model."""

    if settings.GROQ_API_KEY is None:
        raise ValueError(
            "GROQ_API_KEY is missing. Please configure it in the .env file."
        )

    return ChatGroq(
        model=settings.LLM_MODEL,
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        temperature=0,
    )
