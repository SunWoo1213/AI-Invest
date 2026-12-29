import json
from dataclasses import dataclass

from callers import MAX_TOKENS
from schemas import ClaimList, PlainText, Text, Verdict
from tables import TABLE_NAMES, VARIANT_NAMES

SPEND_CAP_USD = 3.0
CLAUDE_TOKEN_FACTOR = 1.3
HIDDEN_INPUT_TOKENS = 2000

MODELS = {
    "gpt-6-luna": {"vendor": "openai", "input_usd": 0.10, "output_usd": 0.50},
    "gpt-6.1-terra": {"vendor": "openai", "input_usd": 1.00, "output_usd": 5.00},
    "claude-haiku-5-5": {"vendor": "anthropic", "input_usd": 0.10, "output_usd": 0.50},
    "claude-sonnet-5-6": {"vendor": "anthropic", "input_usd": 2.00, "output_usd": 10.00},
}

TASK_MODELS = {
    "a": ["gpt-6-luna", "claude-haiku-5-5", "gpt-6.1-terra"],
    "b": ["gpt-6-luna", "claude-haiku-5-5"],
    "c": ["claude-haiku-5-5", "gpt-6-luna", "claude-sonnet-5-6"],
}
CANDIDATES = ["gpt-6-luna", "claude-haiku-5-5"]

ASSUMED_TOKENS = {
    "a": (4000, 800),
    "b": (5300, 1500),
    "b_plain": (5300, 1500),
    "c": (8300, 500),
}

ANSWER_SHAPES = {"a": ClaimList, "b": Text, "b_plain": PlainText, "c": Verdict}

EDITOR_RUNS = (1, 2)


@dataclass(frozen=True)
class Call:
    task: str
    table: str
    model: str
    level: str | None = None
    variant: str | None = None
    run: int | None = None

    @property
    def vendor(self) -> str:
        return MODELS[self.model]["vendor"]

    @property
    def slug(self) -> str:
        parts = [self.task, self.table, self.level, self.variant, f"run{self.run}" if self.run else None, self.model]
        return "_".join(part for part in parts if part)


def plan_calls(tasks: list[str]) -> list[Call]:
    calls = []
    for table in TABLE_NAMES:
        if "a" in tasks:
            calls += [Call("a", table, model) for model in TASK_MODELS["a"]]
        if "b" in tasks:
            for model in TASK_MODELS["b"]:
                calls += [Call("b", table, model, level=level) for level in ("easy", "expert")]
                calls.append(Call("b_plain", table, model, level="easy"))
        if "c" in tasks:
            calls += [Call("c", table, model, variant=variant, run=run)
                      for variant in VARIANT_NAMES for model in TASK_MODELS["c"] for run in EDITOR_RUNS]
    return calls


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    price = MODELS[model]
    return (input_tokens * price["input_usd"] + output_tokens * price["output_usd"]) / 1_000_000


def assumed_tokens(call: Call) -> tuple[int, int]:
    input_tokens, output_tokens = ASSUMED_TOKENS[call.task]
    if call.vendor == "anthropic":
        return round(input_tokens * CLAUDE_TOKEN_FACTOR), round(output_tokens * CLAUDE_TOKEN_FACTOR)
    return input_tokens, output_tokens


def assumed_cost(call: Call) -> float:
    return cost_usd(call.model, *assumed_tokens(call))


def request_bytes(call: Call, instructions: str, user_input: str) -> int:
    schema = json.dumps(ANSWER_SHAPES[call.task].model_json_schema())
    return len((instructions + user_input + schema).encode("utf-8"))


def input_bound(call: Call, instructions: str, user_input: str) -> int:
    input_tokens, _ = assumed_tokens(call)
    return max(2 * input_tokens, request_bytes(call, instructions, user_input) + HIDDEN_INPUT_TOKENS)


def worst_case_cost(call: Call, input_tokens: int) -> float:
    return cost_usd(call.model, input_tokens, MAX_TOKENS)
