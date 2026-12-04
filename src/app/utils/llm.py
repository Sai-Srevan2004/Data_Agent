
from langchain_groq import ChatGroq

from app.config.settings import get_settings


def get_llm() -> ChatGroq:
    settings = get_settings()

    llm = ChatGroq(
        model=settings.LLM_NAME,
        temperature=0,
        api_key=settings.GROQ_API_KEY.get_secret_value(),
    )

    return llm
