from functools import lru_cache

from langchain_groq import ChatGroq

from app.config.settings import get_settings

LLM_TIMEOUT_SECONDS = 30
LLM_MAX_RETRIES = 3


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    settings = get_settings()

    return ChatGroq(
        model=settings.LLM_NAME,
        temperature=0,
        api_key=settings.GROQ_API_KEY.get_secret_value(),
        timeout=LLM_TIMEOUT_SECONDS,
        max_retries=LLM_MAX_RETRIES,
    )