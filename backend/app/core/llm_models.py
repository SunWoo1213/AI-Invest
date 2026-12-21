"""모델과 추론 강도의 조합이 이 앱에서 통하는지 판단한다.

이 앱은 Chat Completions로 도구를 호출하고 temperature를 보낸다. 추론 모델은
추론 강도가 none일 때만 둘을 받는다.

근거(2026-12-21 확인):
- https://developers.openai.com/api/docs/models/gpt-6-luna
  "Chat Completions supports function calling only with reasoning_effort set to none."
- https://developers.openai.com/api/docs/guides/latest-model/gpt-6-astra.md
  "When reasoning effort is not none, remove temperature, top_p, and top_logprobs."
"""

# 추론이 없는 채팅 모델. 여기에 없는 이름은 추론 모델로 보고 추론 강도 설정을 요구한다.
# 모르는 이름을 "추론 아님"으로 보면 temperature를 그대로 보내 호출이 실패한다.
# 접두사로 맞추지 않는다. gpt-4o-transcribe, gpt-4o-realtime-preview처럼
# 같은 접두사를 쓰는 채팅용이 아닌 모델이 있다.
# 출처: https://developers.openai.com/api/docs/deprecations (모두 2027-01-14 종료)
NON_REASONING_MODELS = frozenset(
    {
        "gpt-4o",
        "gpt-4o-2024-08-06",
        "gpt-4o-2024-11-20",
        "gpt-4o-mini",
        "gpt-4o-mini-2024-07-18",
        "gpt-4.1",
        "gpt-4.1-2025-04-14",
        "gpt-4.1-mini",
        "gpt-4.1-mini-2025-04-14",
    }
)

REASONING_OFF = "none"


def reasoning_effort_problem(
    model: str,
    reasoning_effort: str | None,
    *,
    model_setting: str = "model",
    effort_setting: str = "reasoning_effort",
) -> str | None:
    """이 조합으로 호출하면 안 되는 이유와 고치는 법. 문제가 없으면 None."""
    if model in NON_REASONING_MODELS:
        if reasoning_effort is not None:
            return (
                f"{model_setting}={model!r}는 추론 모델이 아니다. "
                f"{effort_setting}를 비운다(지금 값: {reasoning_effort!r})."
            )
        return None
    if reasoning_effort != REASONING_OFF:
        return (
            f"{model_setting}={model!r}는 추론이 없는 모델 목록(app/core/llm_models.py)에 없다. "
            f"추론 모델이면 {effort_setting}={REASONING_OFF}로 설정한다(지금 값: {reasoning_effort!r}). "
            "모델 이름이 틀렸는지도 확인한다."
        )
    return None
