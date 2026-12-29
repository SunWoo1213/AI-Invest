import json
from pathlib import Path

from callers import Reply
from plan import Call, assumed_tokens
from tables import DATA, read_json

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
        return json.dumps(read_json(DATA / "answer_key.json")[call.table][call.variant])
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
