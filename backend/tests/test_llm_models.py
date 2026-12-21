"""모델과 추론 강도의 조합 규칙, 그리고 그 규칙을 쓰는 설정 검증."""
import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.llm_models import reasoning_effort_problem


def _settings(**overrides) -> Settings:
    values = {"_env_file": None, "DATABASE_URL": "sqlite+aiosqlite:///./t.db"}
    values.update(overrides)
    return Settings(**values)


@pytest.mark.parametrize(
    ("model", "effort"),
    [
        ("gpt-4o-mini", None),
        ("gpt-4o-mini-2024-07-18", None),
        ("gpt-4.1-mini", None),
        ("gpt-6-luna", "none"),
        ("gpt-5.4-mini", "none"),
    ],
)
def test_usable_combinations_have_no_problem(model, effort):
    assert reasoning_effort_problem(model, effort) is None


@pytest.mark.parametrize(
    ("model", "effort"),
    [
        ("gpt-6-luna", None),  # 생략하면 API 기본값 medium이 적용된다
        ("gpt-6-luna", "medium"),
        ("gpt-6-luna", "None"),
        ("gpt-4o-mini", "none"),
        ("gpt-4o-mini", "medium"),
        ("gpt-4o-transcribe", None),  # 접두사는 같지만 채팅 모델이 아니다
        ("GPT-4O-MINI", None),
        ("", None),
    ],
)
def test_unusable_combinations_are_reported(model, effort):
    assert reasoning_effort_problem(model, effort)


def test_problem_names_the_settings_to_change():
    problem = reasoning_effort_problem(
        "gpt-6-luna", None, model_setting="CHATBOT_LLM_MODEL", effort_setting="CHATBOT_LLM_REASONING_EFFORT"
    )

    assert "CHATBOT_LLM_MODEL='gpt-6-luna'" in problem
    assert "CHATBOT_LLM_REASONING_EFFORT=none" in problem


def test_default_settings_are_accepted():
    settings = _settings()

    assert settings.REPORT_LLM_MODEL == "gpt-4o-mini"
    assert settings.REPORT_LLM_REASONING_EFFORT is None
    assert settings.CHATBOT_LLM_REASONING_EFFORT is None


def test_reasoning_model_without_effort_stops_startup_and_says_how_to_fix():
    with pytest.raises(ValidationError) as excinfo:
        _settings(REPORT_LLM_MODEL="gpt-6-luna")

    assert "REPORT_LLM_REASONING_EFFORT=none" in str(excinfo.value)


def test_reasoning_model_with_effort_none_is_accepted():
    settings = _settings(REPORT_LLM_MODEL="gpt-6-luna", REPORT_LLM_REASONING_EFFORT="none")

    assert settings.REPORT_LLM_REASONING_EFFORT == "none"


def test_blank_effort_means_not_set_and_spaces_are_trimmed():
    assert _settings(REPORT_LLM_REASONING_EFFORT="").REPORT_LLM_REASONING_EFFORT is None
    assert _settings(REPORT_LLM_MODEL=" gpt-6-luna ", REPORT_LLM_REASONING_EFFORT=" none ").REPORT_LLM_MODEL == "gpt-6-luna"


def test_settings_of_a_switched_off_feature_do_not_stop_startup():
    _settings(ENABLE_AI_REPORT_GENERATION=False, REPORT_LLM_MODEL="gpt-6-luna")
    _settings(ENABLE_LLM_CHATBOT=False, CHATBOT_LLM_MODEL="gpt-6-luna")


def test_chatbot_settings_are_checked_when_the_chatbot_llm_is_on():
    with pytest.raises(ValidationError) as excinfo:
        _settings(ENABLE_LLM_CHATBOT=True, CHATBOT_LLM_MODEL="gpt-6-luna")

    assert "CHATBOT_LLM_REASONING_EFFORT=none" in str(excinfo.value)
