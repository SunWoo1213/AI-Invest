"""후보 모델에 이 앱의 호출을 한 번씩 보내, 통하는지와 사용량을 표로 찍는다.

실제 OpenAI API를 부른다(비용이 든다). 리포트를 생성하거나 저장하지 않는다.
저장소의 .env를 읽지 않고 DB에 연결하지 않는다.

실행 (backend 디렉터리에서):
    python -m scripts.probe_llm_model                       # 기본 후보 네 개
    python -m scripts.probe_llm_model gpt-6-luna            # 모델을 골라서
    python -m scripts.probe_llm_model --jsonl probe.jsonl   # 호출마다 한 줄씩 기록

API 키: 환경변수 OPENAI_API_KEY가 없으면 터미널에서 묻는다(입력이 화면과 셸 기록에 남지 않는다).

종료 코드: 0 = 성공해야 하는 호출이 모두 성공 · 1 = 하나라도 실패 · 2 = 키가 없거나 사용법 오류

무엇을 볼지는 docs/harness/records/project/pr-model-m2a-design-2026-12-21.md 8.3절에 있다.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from typing import Any

from app.core.llm_models import NON_REASONING_MODELS, REASONING_OFF
from app.services.llm_usage import CostResult, cost_usd
from scripts.llm_script_support import (
    ask_for_api_key,
    describe_error,
    isolate_app_settings,
    missing_packages,
    print_install_hint,
    print_redirect_refusal,
    read_environment,
)

DEFAULT_MODELS = ("gpt-4o-mini", "gpt-6-luna", "gpt-5.4-mini", "gpt-5.6-luna")
REQUIRED_PACKAGES = ("openai", "langchain_openai", "langgraph")

CALL_TIMEOUT_SECONDS = 60
EXPECT_SUCCESS = "성공"
EXPECT_FAILURE = "실패"
OBSERVE = "관찰"

# 문서에 "이 조합은 안 된다"는 문장이 있는 모델만 적는다. 그 밖의 모델에서는 예상 없이 관찰한다.
# gpt-6-luna: "Chat Completions supports function calling only with reasoning_effort set to none."
MODELS_DOCUMENTED_TO_REJECT_TOOLS_WITH_REASONING = frozenset({"gpt-6-luna"})

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2


@dataclass(frozen=True)
class Case:
    name: str
    expected: str
    calls: tuple[str, ...]
    reasoning_effort: str | None
    send_temperature: bool
    through_factory: bool


@dataclass
class ProbeResult:
    model: str
    case: str
    call: str
    expected: str
    ok: bool
    note: str
    seconds: float
    usage: dict[str, dict] = field(default_factory=dict)
    cost_usd: float | None = None
    cost_unpriced: tuple[str, ...] = ()
    response_models: tuple[str, ...] = ()
    system_fingerprints: tuple[str, ...] = ()
    error: dict[str, Any] | None = None


def cases_for(model: str) -> list[Case]:
    """모델 하나에 보낼 조합. 앱이 쓸 조합은 성공해야 하고, 나머지는 계획의 전제를 확인한다."""
    app_calls = ("plain", "structured_facts", "structured_evaluation", "agent", "chatbot")
    cache_calls = ("cache_first", "cache_second")
    if model in NON_REASONING_MODELS:
        return [
            Case("앱 조합", EXPECT_SUCCESS, app_calls, None, True, True),
            Case("캐시", OBSERVE, cache_calls, None, True, True),
        ]
    tools_with_reasoning = (
        EXPECT_FAILURE if model in MODELS_DOCUMENTED_TO_REJECT_TOOLS_WITH_REASONING else OBSERVE
    )
    return [
        Case("앱 조합", EXPECT_SUCCESS, app_calls, REASONING_OFF, True, True),
        Case("캐시", OBSERVE, cache_calls, REASONING_OFF, True, True),
        Case("강도 생략 + temperature", OBSERVE, ("plain",), None, True, False),
        Case("medium + 도구", tools_with_reasoning, ("agent",), "medium", False, False),
    ]


def exit_code_for(results: list[ProbeResult], skipped_models: tuple[str, ...] = ()) -> int:
    """확인하지 못한 모델이 있거나, 성공해야 하는 호출이 하나라도 실패했거나, 하나도 돌지 않았으면 실패."""
    must_succeed = [result for result in results if result.expected == EXPECT_SUCCESS]
    if skipped_models or not must_succeed:
        return EXIT_FAILED
    return EXIT_OK if all(result.ok for result in must_succeed) else EXIT_FAILED


def surprising(result: ProbeResult) -> bool:
    if result.expected == EXPECT_SUCCESS:
        return not result.ok
    if result.expected == EXPECT_FAILURE:
        # 문서가 말하는 거절은 400이다. 429나 타임아웃으로 실패한 것은 예상한 실패가 아니다.
        return result.ok or (result.error or {}).get("status") != 400
    return False


def format_row(result: ProbeResult) -> str:
    tokens = _token_totals(result.usage)
    cost = "단가 없음" if result.cost_usd is None else f"${result.cost_usd:.6f}"
    outcome = "성공" if result.ok else "실패"
    mark = "  << 예상과 다름" if surprising(result) else ""
    line = (
        f"{result.model:<14} {result.case:<22} {result.call:<22} 예상={result.expected:<3} 결과={outcome} "
        f"{result.seconds:5.1f}s 입력={tokens['input']} 출력={tokens['output']} "
        f"캐시읽기={tokens['cache_read']} 캐시쓰기={tokens['cache_creation']} 추론={tokens['reasoning']} "
        f"{cost} 응답모델={','.join(result.response_models) or '-'}{mark}"
    )
    if result.error:
        error = result.error
        line += (
            f"\n    HTTP {error['status']} code={error['code']} param={error['param']} "
            f"[{error['type']}] {error['message']}"
        )
    elif result.note:
        line += f"\n    {result.note}"
    return line


def _token_totals(usage_by_model: dict[str, dict]) -> dict[str, int]:
    totals = {"input": 0, "output": 0, "cache_read": 0, "cache_creation": 0, "reasoning": 0}
    for usage in usage_by_model.values():
        totals["input"] += usage.get("input_tokens") or 0
        totals["output"] += usage.get("output_tokens") or 0
        input_details = usage.get("input_token_details") or {}
        totals["cache_read"] += input_details.get("cache_read") or 0
        totals["cache_creation"] += input_details.get("cache_creation") or 0
        totals["reasoning"] += (usage.get("output_token_details") or {}).get("reasoning") or 0
    return totals


class _FixedSearch:
    """검색 도구의 안쪽을 대신한다. 도구 정의는 운영과 같게 두고 외부 검색만 없앤다."""

    def invoke(self, _query: str) -> str:
        return "No results (probe run: external search is disabled)."


def _cacheable_prefix() -> str:
    # 캐시는 앞부분이 1,024토큰 이상일 때 생긴다. 넉넉히 넘기려고 같은 문장을 번호만 바꿔 반복한다.
    lines = [f"{index}. 이 문장은 프롬프트 캐시를 확인하기 위한 고정 문장입니다." for index in range(1, 181)]
    return "다음은 참고 자료입니다. 내용은 중요하지 않습니다.\n" + "\n".join(lines)


def build_probe_model(model: str, case: Case, temperature: float, api_key: str):
    """조합 하나에 쓸 모델 객체. 앱이 쓸 조합은 앱의 팩토리로 만든다."""
    from langchain_openai import ChatOpenAI

    from app.services.llm_factory import build_chat_model

    if case.through_factory:
        return build_chat_model(
            model=model,
            temperature=temperature,
            reasoning_effort=case.reasoning_effort,
            timeout=CALL_TIMEOUT_SECONDS,
            max_retries=0,
        )
    # 팩토리가 거부하는 조합은 직접 만든다. 호출 경로는 팩토리와 같게 Chat Completions로 고정한다.
    kwargs: dict[str, Any] = {
        "model": model,
        "api_key": api_key,
        "use_responses_api": False,
        "timeout": CALL_TIMEOUT_SECONDS,
        "max_retries": 0,
    }
    if case.send_temperature:
        kwargs["temperature"] = temperature
    if case.reasoning_effort is not None:
        kwargs["reasoning_effort"] = case.reasoning_effort
    return ChatOpenAI(**kwargs)


def _run_call(model: str, case: Case, call: str, action: Callable[[Any], tuple[bool, str]], api_key: str):
    """호출 하나를 사용량 집계 안에서 돌려 결과 한 줄을 만든다."""
    from langchain_core.callbacks import BaseCallbackHandler, get_usage_metadata_callback

    class ResponseMetadata(BaseCallbackHandler):
        def __init__(self) -> None:
            self.fingerprints: list[str] = []

        def on_llm_end(self, response, **_kwargs) -> None:
            for generations in response.generations:
                for generation in generations:
                    metadata = getattr(getattr(generation, "message", None), "response_metadata", None) or {}
                    if metadata.get("system_fingerprint"):
                        self.fingerprints.append(metadata["system_fingerprint"])

    metadata = ResponseMetadata()
    ok, note, error = False, "", None
    started = time.perf_counter()
    with get_usage_metadata_callback() as usage_callback:
        try:
            ok, note = action({"callbacks": [metadata]})
        except Exception as exc:  # 어떤 실패든 한 줄로 기록하고 다음 호출로 넘어간다
            error = describe_error(exc, api_key)
    seconds = time.perf_counter() - started
    usage = {name: dict(value) for name, value in usage_callback.usage_metadata.items()}
    cost: CostResult = cost_usd(usage)
    return ProbeResult(
        model=model,
        case=case.name,
        call=call,
        expected=case.expected,
        ok=ok,
        note=note,
        seconds=seconds,
        usage=usage,
        cost_usd=cost.usd,
        cost_unpriced=cost.unpriced,
        response_models=tuple(usage),
        system_fingerprints=tuple(dict.fromkeys(metadata.fingerprints)),
        error=error,
    )


def _probe_model(model: str, api_key: str, emit: Callable[[ProbeResult], None]) -> list[ProbeResult]:
    from langchain_core.messages import AIMessage, ToolMessage
    from langgraph.prebuilt import create_react_agent

    from app.core.config import settings
    from app.services import chat_llm
    from app.services.graph import tools as graph_tools
    from app.services.graph.llm import REPORT_LLM_TEMPERATURE
    from app.services.graph.nodes import EvaluationResult, StructuredFacts

    def plain(llm, text: str):
        def action(config):
            content = llm.invoke([("human", text)], config=config).content
            return bool(content), "" if content else "응답 본문이 비어 있다"

        return action

    def structured(llm, schema, text: str, **kwargs):
        def action(config):
            result = llm.with_structured_output(schema, **kwargs).invoke(text, config=config)
            if isinstance(result, schema):
                return True, ""
            return False, f"{schema.__name__} 객체가 아니라 {type(result).__name__}이 왔다"

        return action

    def agent(llm):
        def action(config):
            graph = create_react_agent(llm, tools=graph_tools.tools, prompt="질문에 답하세요.")
            question = "반드시 calculator_tool을 써서 12.5 곱하기 8을 계산해 주세요."
            messages = graph.invoke({"messages": [("user", question)]}, config=config)["messages"]
            tool_results = [message for message in messages if isinstance(message, ToolMessage)]
            if not tool_results:
                return False, "도구를 부르지 않고 답했다"
            # 없는 도구를 부르거나 인자가 틀려도 ToolMessage는 생긴다(status가 error다).
            if all(message.status == "error" for message in tool_results):
                return False, "도구 호출이 모두 오류로 끝났다"
            # 앱은 마지막 메시지의 본문을 리포트 재료로 쓴다.
            last = messages[-1]
            if not isinstance(last, AIMessage) or last.tool_calls or not last.content:
                return False, "도구 결과를 받은 뒤 최종 답이 없다"
            return True, "도구 왕복 확인"

        return action

    cache_text = _cacheable_prefix() + "\n\n위 자료와 관계없이 '확인'이라고만 답하세요."
    results: list[ProbeResult] = []
    previous_key, previous_search = settings.OPENAI_API_KEY, graph_tools._ddg_search
    settings.OPENAI_API_KEY = api_key
    graph_tools._ddg_search = _FixedSearch()
    try:
        for case in cases_for(model):
            report_llm = build_probe_model(model, case, REPORT_LLM_TEMPERATURE, api_key)
            chat_model = build_probe_model(model, case, chat_llm.CHATBOT_LLM_TEMPERATURE, api_key)
            actions = {
                "plain": plain(report_llm, "한 문장으로 인사해 주세요."),
                "structured_facts": structured(
                    report_llm,
                    StructuredFacts,
                    "ticker를 NVDA로만 채우고 나머지 항목은 비워 두세요.",
                    method="function_calling",
                ),
                "structured_evaluation": structured(
                    report_llm,
                    EvaluationResult,
                    "다음 리포트를 평가하세요: '테스트 문장입니다.' feedback은 한 문장으로 쓰세요.",
                    method="function_calling",
                ),
                "agent": agent(report_llm),
                "chatbot": structured(
                    chat_model,
                    chat_llm.LlmChatPlan,
                    [("system", chat_llm.SYSTEM_PROMPT), ("human", "안녕하세요. 무엇을 도와줄 수 있나요?")],
                ),
                "cache_first": plain(report_llm, cache_text),
                "cache_second": plain(report_llm, cache_text),
            }
            for call in case.calls:
                result = _run_call(model, case, call, actions[call], api_key)
                results.append(result)
                emit(result)
    finally:
        settings.OPENAI_API_KEY = previous_key
        graph_tools._ddg_search = previous_search
    return results


def _check_access(model: str, api_key: str) -> tuple[bool, str]:
    """이 계정이 모델에 접근할 수 있는지. (호출을 보낼지, 한 줄 설명). 인증 실패는 그대로 올린다."""
    import openai

    client = openai.OpenAI(api_key=api_key, max_retries=0, timeout=30)
    try:
        info = client.models.retrieve(model)
    except openai.AuthenticationError:
        raise
    except openai.PermissionDeniedError:
        # 모델 조회 권한이 없는 제한 키일 수 있다. 채팅 호출은 될 수 있으니 보내 본다.
        return True, "모델 조회 권한 없음(HTTP 403), 호출은 보내 본다"
    except openai.APIError as exc:
        error = describe_error(exc, api_key)
        return False, f"접근 불가: HTTP {error['status']} code={error['code']} [{error['type']}]"
    shutdown = getattr(info, "shutdown_date", None)
    return True, f"접근 가능, 종료일={shutdown or '응답에 없음'}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m scripts.probe_llm_model",
        description="후보 모델에 이 앱의 호출을 한 번씩 보낸다. 실제 OpenAI API를 부른다(비용이 든다).",
    )
    parser.add_argument("models", nargs="*", default=list(DEFAULT_MODELS), help="확인할 모델 이름")
    parser.add_argument("--jsonl", help="호출마다 한 줄씩 기록할 파일(원본 사용량 포함)")
    args = parser.parse_args(argv)

    missing = missing_packages(REQUIRED_PACKAGES)
    if missing:
        print_install_hint(missing, "scripts.probe_llm_model")
        return EXIT_USAGE

    api_key, base_url, redirecting = read_environment()
    if redirecting:
        print_redirect_refusal(redirecting)
        return EXIT_USAGE
    api_key = api_key or ask_for_api_key()
    if not api_key:
        return EXIT_USAGE

    isolate_app_settings()
    import openai

    print(f"요청을 보내는 주소: {base_url}")

    results: list[ProbeResult] = []
    skipped: list[str] = []
    jsonl = open(args.jsonl, "w", encoding="utf-8") if args.jsonl else None  # noqa: SIM115 - 끝에서 닫는다

    def emit(result: ProbeResult) -> None:
        print(format_row(result), flush=True)
        if jsonl:
            jsonl.write(json.dumps(asdict(result), ensure_ascii=False) + "\n")

    try:
        for model in args.models:
            try:
                accessible, description = _check_access(model, api_key)
            except openai.AuthenticationError:
                print("인증 실패: API 키를 확인한다.", file=sys.stderr)
                return EXIT_FAILED
            print(f"\n== {model}: {description}")
            if accessible:
                results.extend(_probe_model(model, api_key, emit))
            else:
                skipped.append(model)
    finally:
        if jsonl:
            jsonl.close()

    priced = [result.cost_usd for result in results if result.cost_usd is not None]
    print(f"\n호출 {len(results)}건, 값을 매긴 호출의 합계 ${sum(priced):.6f} ({len(priced)}건)")
    unexpected = [result for result in results if surprising(result)]
    if unexpected:
        print(f"예상과 다른 호출 {len(unexpected)}건: " + ", ".join(f"{r.model}/{r.case}/{r.call}" for r in unexpected))
    if skipped:
        print("확인하지 못한 모델: " + ", ".join(skipped))
    code = exit_code_for(results, tuple(skipped))
    print("결과: " + ("성공해야 하는 호출이 모두 성공" if code == EXIT_OK else "실패했거나 확인하지 못한 것이 있다"))
    return code


if __name__ == "__main__":
    sys.exit(main())
