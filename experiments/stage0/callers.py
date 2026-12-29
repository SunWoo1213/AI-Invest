import json
from dataclasses import dataclass

from pydantic import BaseModel, ValidationError

from schemas import ENUM_VALUES

MAX_TOKENS = 16000
EFFORT = "medium"

ANTHROPIC_STOPS = {
    "end_turn": None,
    "max_tokens": "truncated_by_limit",
    "refusal": "refusal",
    "schema_enforcement_failed": "schema_mismatch",
}
OPENAI_INCOMPLETE = {
    "max_output_tokens": "truncated_by_limit",
    "content_filter": "refusal",
}


@dataclass
class Reply:
    text: str | None
    stop: str
    failure: str | None
    input_tokens: int
    output_tokens: int
    thinking_tokens: int | None


def read_anthropic(message) -> Reply:
    texts = [block.text for block in message.content if block.type == "text"]
    usage = message.usage
    details = usage.output_tokens_details
    return Reply(
        text=texts[-1] if texts else None,
        stop=message.stop_reason,
        failure=ANTHROPIC_STOPS.get(message.stop_reason, "unexpected_stop"),
        input_tokens=usage.input_tokens,
        output_tokens=usage.output_tokens,
        thinking_tokens=details.thinking_tokens if details else None,
    )


def read_openai(response) -> Reply:
    texts, refused = [], False
    for item in response.output:
        if item.type != "message":
            continue
        for part in item.content:
            if part.type == "refusal":
                refused = True
            elif part.type == "output_text":
                texts.append(part.text)
    reason = response.incomplete_details.reason if response.incomplete_details else None
    if refused:
        failure = "refusal"
    elif response.status == "completed":
        failure = None
    elif response.status == "incomplete":
        failure = OPENAI_INCOMPLETE.get(reason, "unexpected_stop")
    else:
        failure = "unexpected_stop"
    usage = response.usage
    return Reply(
        text="".join(texts) or None,
        stop=f"{response.status}:{reason}" if reason else response.status,
        failure=failure,
        input_tokens=usage.input_tokens if usage else 0,
        output_tokens=usage.output_tokens if usage else 0,
        thinking_tokens=usage.output_tokens_details.reasoning_tokens if usage else None,
    )


def call_openai(client, model: str, instructions: str, user_input: str, schema_name: str, schema: dict) -> Reply:
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=user_input,
        text={"format": {"type": "json_schema", "name": schema_name, "schema": schema, "strict": True}},
        reasoning={"effort": EFFORT},
        max_output_tokens=MAX_TOKENS,
        store=False,
    )
    return read_openai(response)


def call_anthropic(client, model: str, instructions: str, user_input: str, schema: dict) -> Reply:
    message = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        system=instructions,
        messages=[{"role": "user", "content": user_input}],
        output_config={"effort": EFFORT, "format": {"type": "json_schema", "schema": schema}},
    )
    return read_anthropic(message)


def fix_enum_case(data) -> int:
    fixes = 0
    if isinstance(data, list):
        return sum(fix_enum_case(item) for item in data)
    if not isinstance(data, dict):
        return 0
    for key, value in data.items():
        allowed = ENUM_VALUES.get(key)
        if allowed and isinstance(value, str) and value not in allowed and value.lower() in allowed:
            data[key] = value.lower()
            fixes += 1
        else:
            fixes += fix_enum_case(value)
    return fixes


def parse_reply(text: str, model: type[BaseModel]) -> tuple[BaseModel | None, str | None, int]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None, "schema_mismatch", 0
    fixes = fix_enum_case(data)
    try:
        return model.model_validate(data), None, fixes
    except ValidationError:
        return None, "schema_mismatch", fixes
