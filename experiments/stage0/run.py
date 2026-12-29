import argparse
import json
import os
import sys
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import anthropic
import openai

from callers import Reply, call_anthropic, call_openai, parse_reply
from checks import claim_problems, count_claims, count_text, self_check, text_problems
from dry import dry_reply
from plan import (
    ANSWER_SHAPES,
    MODELS,
    SPEND_CAP_USD,
    Call,
    assumed_cost,
    cost_usd,
    input_bound,
    plan_calls,
    worst_case_cost,
)
from prompts import build_claims_prompt, build_editor_prompt, build_text_prompt
from report import write_review, write_summary
from schemas import plain_to_text
from tables import build_variants, load_answer_key, load_glossary, load_tables

RUNS = Path(__file__).parent / "runs"
KEY_NAMES = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}
KEY_REJECTED = (
    openai.AuthenticationError, openai.PermissionDeniedError,
    anthropic.AuthenticationError, anthropic.PermissionDeniedError,
)
API_ERRORS = (openai.APIError, anthropic.APIError)


class StopRun(Exception):
    pass


def error_name(error: Exception) -> str:
    status = getattr(error, "status_code", None)
    return f"{type(error).__name__}:{status}" if status else type(error).__name__


class RealBackend:
    def __init__(self, vendors: set[str]):
        missing = [KEY_NAMES[v] for v in sorted(vendors) if not os.environ.get(KEY_NAMES[v])]
        if missing:
            raise StopRun(f"키가 든 환경변수가 비어 있다: {', '.join(missing)}. 키를 환경변수로 넣고 다시 돌린다.")
        self.clients = {}
        if "openai" in vendors:
            self.clients["openai"] = openai.OpenAI()
        if "anthropic" in vendors:
            self.clients["anthropic"] = anthropic.Anthropic()

    def check_models(self, models: set[str]) -> None:
        for model in sorted(models):
            try:
                self.clients[MODELS[model]["vendor"]].models.retrieve(model)
            except (openai.NotFoundError, anthropic.NotFoundError):
                raise StopRun(f"모델 {model}을 찾지 못했다. 이름이 바뀌었는지 공식 문서에서 확인한다.") from None
            except KEY_REJECTED as error:
                raise StopRun(f"{MODELS[model]['vendor']} 키가 거부됐다({error_name(error)}).") from None
            except API_ERRORS as error:
                raise StopRun(f"모델 {model}을 확인하지 못했다({error_name(error)}).") from None

    def ask(self, call: Call, instructions: str, user_input: str) -> Reply:
        schema = ANSWER_SHAPES[call.task].model_json_schema()
        try:
            if call.vendor == "openai":
                return call_openai(self.clients["openai"], call.model, instructions, user_input,
                                   ANSWER_SHAPES[call.task].__name__, schema)
            return call_anthropic(self.clients["anthropic"], call.model, instructions, user_input, schema)
        except KEY_REJECTED as error:
            raise StopRun(f"{call.vendor} 키가 거부됐다({error_name(error)}).") from None
        except API_ERRORS as error:
            return Reply(None, error_name(error), "api_error", 0, 0, None)


class DryBackend:
    def ask(self, call: Call, instructions: str, user_input: str) -> Reply:
        return dry_reply(call)


def build_request(call: Call, tables, glossary, variants) -> tuple[str, str]:
    table = tables[call.table]
    if call.task == "a":
        return build_claims_prompt(table)
    if call.task in ("b", "b_plain"):
        return build_text_prompt(table, table.claims, call.level, glossary, numbered=call.task == "b")
    variant = variants[call.table][call.variant]
    return build_editor_prompt(table, variant.claims, variant.easy, variant.expert, glossary)


def count_answer(call: Call, answer, tables, answer_key) -> tuple[dict | None, list[str]]:
    if answer is None:
        return None, []
    table = tables[call.table]
    if call.task == "a":
        counts = count_claims(answer, table.facts)
        return counts, claim_problems(counts)
    if call.task == "b":
        counts = count_text(answer, table.facts, table.claims)
        return counts, text_problems(counts, call.level)
    if call.task == "b_plain":
        counts = count_text(plain_to_text(answer), table.facts, None)
        return counts, text_problems(counts, call.level)
    expected = answer_key[call.table][call.variant]
    return {"matches": {k: None if v == "either" else getattr(answer, k) == v for k, v in expected.items()}}, []


def run_one(number: int, call: Call, request: tuple[str, str], backend, tables, answer_key, mode: str) -> dict:
    instructions, user_input = request
    started = time.monotonic()
    reply = backend.ask(call, instructions, user_input)
    seconds = time.monotonic() - started
    answer, failure, fixes = None, reply.failure, 0
    if failure is None and reply.text is None:
        failure = "schema_mismatch"
    elif failure is None:
        answer, failure, fixes = parse_reply(reply.text, ANSWER_SHAPES[call.task])
    counts, problems = count_answer(call, answer, tables, answer_key)
    return {
        "number": number,
        "mode": mode,
        "call": asdict(call),
        "request": {"model": call.model, "instructions": instructions, "input": user_input,
                    "answer_shape": ANSWER_SHAPES[call.task].__name__},
        "reply": {"text": reply.text, "stop": reply.stop, "failure": failure, "enum_case_fixed": fixes},
        "usage": {"input_tokens": reply.input_tokens, "output_tokens": reply.output_tokens,
                  "thinking_tokens": reply.thinking_tokens},
        "seconds": seconds,
        "cost_usd": cost_usd(call.model, reply.input_tokens, reply.output_tokens),
        "answer": answer.model_dump() if answer is not None else None,
        "counts": counts,
        "problems": problems,
    }


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def parse_args(argv):
    parser = argparse.ArgumentParser(description="단계 0 작은 시험")
    parser.add_argument("--dry-run", action="store_true", help="키 없이 가짜 응답으로 끝까지 돈다")
    parser.add_argument("--spend", action="store_true", help="실제 모델을 부른다. 돈이 든다")
    parser.add_argument("--task", choices=["a", "b", "c"], help="일 하나만 돌린다")
    parser.add_argument("--out", type=Path, default=RUNS, help="결과 폴더를 만들 곳")
    parser.add_argument("--seed", type=int, help="판정지를 섞는 씨앗")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.dry_run == args.spend:
        print("--dry-run과 --spend 가운데 하나만 붙인다. 실제 모델은 --spend를 붙여야 부른다.")
        return 2
    mode = "dry" if args.dry_run else "real"

    tables, glossary = load_tables(), load_glossary()
    try:
        answer_key = load_answer_key()
    except ValueError as error:
        print(f"답지가 규칙에 맞지 않아 돌지 않는다: {error}")
        return 1
    problems = self_check(tables)
    if problems:
        print("심은 글의 자체 확인에서 떨어져 돌지 않는다:")
        for problem in problems:
            print(f"- {problem}")
        return 1
    print("자체 확인: 멀쩡한 글 2벌과 심은 글 10벌이 모두 지났다.")
    variants = {name: {v.name: v for v in build_variants(table)} for name, table in tables.items()}

    calls = plan_calls([args.task] if args.task else ["a", "b", "c"])
    assumed_total = sum(assumed_cost(call) for call in calls)
    print(f"호출 {len(calls)}번, 가정한 토큰 크기로 추정한 비용 {assumed_total:.4f}달러(잰 값이 아니다), "
          f"상한 {SPEND_CAP_USD}달러.")

    try:
        if mode == "real":
            backend = RealBackend({call.vendor for call in calls})
            backend.check_models({call.model for call in calls})
        else:
            backend = DryBackend()
    except StopRun as stop:
        print(stop)
        return 2

    started = datetime.now()
    folder = args.out / (started.strftime("%Y%m%d-%H%M%S") + ("-dry" if mode == "dry" else ""))
    (folder / "calls").mkdir(parents=True)
    records, stopped, spent = [], None, 0.0
    for number, call in enumerate(calls, start=1):
        request = build_request(call, tables, glossary, variants)
        bound = input_bound(call, *request)
        worst = worst_case_cost(call, bound)
        if spent + worst > SPEND_CAP_USD:
            stopped = (f"{number}번째 호출 전에 쓴 돈 {spent:.4f}달러에 이 호출의 최악 비용 "
                       f"{worst:.4f}달러를 더하면 상한 {SPEND_CAP_USD}달러를 넘는다")
            break
        try:
            record = run_one(number, call, request, backend, tables, answer_key, mode)
        except StopRun as stop:
            stopped = str(stop)
            break
        spent += record["cost_usd"]
        records.append(record)
        write_json(folder / "calls" / f"{number:03d}_{call.slug}.json", record)
        print(f"{number:3d}/{len(calls)} {call.slug} {record['reply']['failure'] or 'ok'} 누적 {spent:.4f}달러")
        if record["usage"]["input_tokens"] > bound:
            stopped = (f"{number}번째 호출의 응답이 들어간 토큰 {record['usage']['input_tokens']}개를 보고했다. "
                       f"상한 계산에 쓴 최악의 입력 {bound}토큰보다 많아서 그 자리에서 멈춘다")
            break

    seed = args.seed if args.seed is not None else int(started.strftime("%H%M%S"))
    write_json(folder / "counts.json", [
        {"number": r["number"], "call": r["call"], "failure": r["reply"]["failure"],
         "enum_case_fixed": r["reply"]["enum_case_fixed"], "counts": r["counts"], "problems": r["problems"]}
        for r in records
    ])
    (folder / "summary.md").write_text(
        write_summary(records, calls, stopped, mode, started.isoformat(timespec="seconds"), answer_key, assumed_total),
        encoding="utf-8",
    )
    review, answers = write_review(records, tables, glossary, seed)
    (folder / "review.md").write_text(review, encoding="utf-8")
    (folder / "answers.md").write_text(answers, encoding="utf-8")
    print(f"결과: {folder}")
    if stopped:
        print(f"멈춤: {stopped}")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
