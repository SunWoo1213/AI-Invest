import json
from pathlib import Path

from callers import Reply
from plan import Call, assumed_tokens
from tables import DATA, load_answer_key

CANNED = Path(__file__).parent / "canned"


def canned_path(call: Call) -> Path:
    canned = CANNED / f"{call.task}_{call.table}.json"
    if canned.exists():
        return canned
    if call.task == "a":
        return DATA / call.table / "claims.json"
    if call.task == "b":
        return DATA / call.table / f"{call.level}.json"
    raise FileNotFoundError(f"연습 모드의 가짜 응답이 없다: {canned.name}")


def canned_text(call: Call) -> str:
    if call.task == "c":
        expected = load_answer_key()[call.table][call.variant]
        return json.dumps({k: "fail" if v == "fail" else "pass" for k, v in expected.items()})
    return canned_path(call).read_text(encoding="utf-8")


def dry_reply(call: Call) -> Reply:
    input_tokens, output_tokens = assumed_tokens(call)
    return Reply(
        text=canned_text(call),
        stop="dry_run",
        failure=None,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        thinking_tokens=None,
    )
