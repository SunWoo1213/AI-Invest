from langchain_openai import ChatOpenAI

from ...core.config import settings
from ..llm_factory import build_chat_model

REPORT_LLM_TEMPERATURE = 0.2


def get_llm() -> ChatOpenAI:
    return build_chat_model(
        model=settings.REPORT_LLM_MODEL,
        temperature=REPORT_LLM_TEMPERATURE,
        reasoning_effort=settings.REPORT_LLM_REASONING_EFFORT,
    )
