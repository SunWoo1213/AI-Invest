"""채팅 모델을 만드는 한 곳. 리포트 파이프라인과 챗봇이 함께 쓴다."""

from langchain_openai import ChatOpenAI

from ..core.config import settings
from ..core.llm_models import reasoning_effort_problem


def build_chat_model(
    *,
    model: str,
    temperature: float,
    reasoning_effort: str | None,
    timeout: float | None = None,
    max_retries: int | None = None,
) -> ChatOpenAI:
    problem = reasoning_effort_problem(model, reasoning_effort)
    if problem:
        raise ValueError(problem)

    kwargs = {
        "model": model,
        "temperature": temperature,
        "api_key": settings.OPENAI_API_KEY,
        # langchain-openai 1.6.3부터 gpt-6 + 도구 호출을 Responses API로 자동 전환한다.
        # 패키지를 올려도 호출 경로가 바뀌지 않게 Chat Completions로 고정한다.
        "use_responses_api": False,
    }
    # None인 값은 넘기지 않는다. 넘기지 않으면 라이브러리 기본값을 쓴다.
    if reasoning_effort is not None:
        kwargs["reasoning_effort"] = reasoning_effort
    if timeout is not None:
        kwargs["timeout"] = timeout
    if max_retries is not None:
        kwargs["max_retries"] = max_retries
    return ChatOpenAI(**kwargs)
