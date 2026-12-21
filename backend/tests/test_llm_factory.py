"""모델 팩토리가 OpenAI에 보내는 요청. 네트워크를 쓰지 않고 요청 본문만 만들어 본다."""
import pytest
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.core.config import settings
from app.services import chat_llm
from app.services.graph import llm as report_llm
from app.services.llm_factory import build_chat_model

MESSAGES = [("human", "안녕")]


class _Answer(BaseModel):
    text: str


@tool
def _add(a: int, b: int) -> int:
    """두 수를 더한다."""
    return a + b


def _payload(model: ChatOpenAI) -> dict:
    return model._get_request_payload(MESSAGES)


def _tool_payload(model: ChatOpenAI) -> dict:
    bound = model.bind_tools([_add])
    return model._get_request_payload(MESSAGES, **bound.kwargs)


def _structured_payload(model: ChatOpenAI, **kwargs) -> dict:
    bound = model.with_structured_output(_Answer, **kwargs).first
    return model._get_request_payload(MESSAGES, **bound.kwargs)


@pytest.fixture(autouse=True)
def _api_key(monkeypatch):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "test-key")


def test_report_model_sends_the_same_requests_as_before_the_factory():
    before = ChatOpenAI(model="gpt-4o-mini", temperature=0.2, api_key="test-key")
    after = report_llm.get_llm()

    assert _payload(after) == _payload(before)
    assert _tool_payload(after) == _tool_payload(before)
    assert _structured_payload(after, method="function_calling") == _structured_payload(
        before, method="function_calling"
    )
    assert after.request_timeout == before.request_timeout
    assert after.max_retries == before.max_retries


def test_chatbot_model_sends_the_same_request_as_before_the_factory(monkeypatch):
    before = ChatOpenAI(
        model=settings.CHATBOT_LLM_MODEL,
        temperature=0.3,
        api_key="test-key",
        timeout=settings.CHATBOT_LLM_TIMEOUT_SECONDS,
        max_retries=0,
    )
    captured = {}
    real_build = build_chat_model

    def spy(**kwargs):
        captured["model"] = real_build(**kwargs)
        return captured["model"]

    monkeypatch.setattr("app.services.llm_factory.build_chat_model", spy)
    chat_llm._get_structured_llm()
    after = captured["model"]

    assert _structured_payload(after) == _structured_payload(before)
    assert after.request_timeout == before.request_timeout
    assert after.max_retries == 0


def test_requests_stay_on_chat_completions_for_a_gpt_6_model_with_tools():
    model = build_chat_model(model="gpt-6-luna", temperature=0.2, reasoning_effort="none")

    # 설치된 1.6.2는 이 값이 없어도 Chat Completions로 보낸다. 1.6.3부터는 값이 없으면
    # Responses API로 바꾸므로, 결과와 함께 값을 명시했는지도 확인한다.
    assert model.use_responses_api is False
    assert model._use_responses_api(_tool_payload(model)) is False


def test_reasoning_model_request_carries_effort_none_and_temperature():
    payload = _payload(build_chat_model(model="gpt-6-luna", temperature=0.2, reasoning_effort="none"))

    assert payload["model"] == "gpt-6-luna"
    assert payload["reasoning_effort"] == "none"
    assert payload["temperature"] == 0.2


def test_unusable_combination_is_refused_before_any_request():
    with pytest.raises(ValueError, match="none"):
        build_chat_model(model="gpt-6-luna", temperature=0.2, reasoning_effort="medium")


def test_report_model_follows_the_settings(monkeypatch):
    monkeypatch.setattr(settings, "REPORT_LLM_MODEL", "gpt-6-luna")
    monkeypatch.setattr(settings, "REPORT_LLM_REASONING_EFFORT", "none")

    payload = _payload(report_llm.get_llm())

    assert payload["model"] == "gpt-6-luna"
    assert payload["reasoning_effort"] == "none"


def test_chatbot_model_follows_the_settings(monkeypatch):
    monkeypatch.setattr(settings, "CHATBOT_LLM_MODEL", "gpt-6-luna")
    monkeypatch.setattr(settings, "CHATBOT_LLM_REASONING_EFFORT", "none")

    bound = chat_llm._get_structured_llm().first

    assert bound.bound.model_name == "gpt-6-luna"
    assert bound.bound.reasoning_effort == "none"
