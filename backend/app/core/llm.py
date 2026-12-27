
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel

from .config import settings


def get_chat_model() -> BaseChatModel:
    """Create and return the configured chat model."""

    if settings.LLM_PROVIDER == "groq":
        if settings.GROQ_API_KEY is None:
            raise ValueError(
                "GROQ_API_KEY is missing. Please configure it in the .env file."
            )

        return init_chat_model(
            model=settings.LLM_MODEL,
            model_provider="groq",
            api_key=settings.GROQ_API_KEY.get_secret_value(),
            temperature=0,
        )

    raise ValueError(
        f"Unsupported LLM provider: {settings.LLM_PROVIDER}"
    )
