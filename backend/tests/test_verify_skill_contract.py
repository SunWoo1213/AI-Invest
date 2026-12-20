"""verify-ai-invest 스킬과 Settings가 어긋나면 실패한다.

스킬은 CI 밖에서 돌기 때문에, 설정을 지우거나 더해도 CI는 스킬이 깨진 것을 몰랐다.
이 테스트가 그 사이를 잇는다.
"""
import importlib.util
import re
from pathlib import Path

from app.core.config import Settings

SCRIPTS = Path(__file__).resolve().parents[2] / ".claude" / "skills" / "verify-ai-invest" / "scripts"
SECRET_SUFFIXES = ("_KEY", "_TOKEN", "_SECRET", "_PASSWORD", "_CLIENT_ID")


def _hermetic():
    spec = importlib.util.spec_from_file_location("verify_hermetic", SCRIPTS / "hermetic.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _env_sh_exports() -> dict[str, str]:
    exports = {}
    for line in (SCRIPTS / "env.sh").read_text().splitlines():
        line = line.strip()
        if line.startswith("export "):
            for name, value in re.findall(r"\b([A-Z][A-Z0-9_]*)=(\"[^\"]*\"|\S*)", line[len("export "):]):
                exports[name] = value
    return exports


def test_every_setting_has_a_rule_and_every_rule_has_a_setting():
    assert set(_hermetic().RULES) == set(Settings.model_fields)


def test_switches_and_credentials_are_never_left_to_their_defaults():
    hermetic = _hermetic()
    for name, rule in hermetic.RULES.items():
        if name.startswith("ENABLE_"):
            assert isinstance(rule, tuple), f"{name}: 켜고 끄는 설정은 값을 명시한다"
        if name.endswith(SECRET_SUFFIXES) and name != "SECRET_KEY":
            assert rule == hermetic.EMPTY, f"{name}: 외부 자격 증명은 비운다"


def test_env_sh_exports_what_the_rules_require_and_nothing_unknown():
    hermetic = _hermetic()
    exports = _env_sh_exports()
    assert set(exports) - set(hermetic.RULES) == hermetic.NON_SETTINGS_EXPORTS
    for name, rule in hermetic.RULES.items():
        if rule == hermetic.DEFAULT:
            assert name not in exports, f"{name}: 기본값이어야 하는데 env.sh가 값을 준다"
        elif rule == hermetic.EMPTY:
            assert exports.get(name) == "", f"{name}: env.sh가 빈 값으로 export해야 한다"
        elif rule == hermetic.PER_RUN:
            assert exports.get(name), f"{name}: env.sh가 값을 만들어 export해야 한다"
        else:
            expected = str(rule[1]).lower() if isinstance(rule[1], bool) else str(rule[1])
            assert exports.get(name) == expected, f"{name}: env.sh 값이 규칙과 다르다"
