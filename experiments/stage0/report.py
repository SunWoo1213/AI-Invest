import math
import random

from checks import RECHECK_AT, cells_to_recheck, score_editor
from plan import CANDIDATES, MODELS, TASK_MODELS
from render import fill, render_claims, render_facts, render_text
from schemas import ClaimList, PlainText, Text, plain_to_text
from tables import Table

LIST_LABELS = ["가", "나", "다", "라"]
GROUP_LABELS = ["ㄱ", "ㄴ", "ㄷ", "ㄹ"]
PASS_TARGETS = {"caught": 8, "clean_false_fail": 0, "other_false_fail_percent": 10}
COARSE_BELOW_CELLS = 15
WILSON_Z = 1.959963984540054
VENDOR_LABELS = {"openai": "GPT", "anthropic": "Claude"}


def money(value: float) -> str:
    return f"{value:.4f}"


def percent(value: float) -> str:
    return f"{100 * value:.1f}%"


def wilson_interval(hits: int, total: int) -> tuple[float, float]:
    rate, z2 = hits / total, WILSON_Z ** 2
    center = (rate + z2 / (2 * total)) / (1 + z2 / total)
    half = WILSON_Z * math.sqrt(rate * (1 - rate) / total + z2 / (4 * total ** 2)) / (1 + z2 / total)
    return max(0.0, center - half), min(1.0, center + half)


def editor_results(score: dict) -> dict[int, str]:
    if score["missing_verdicts"]:
        unmeasurable = f"잴 수 없음(받지 못한 판정 {score['missing_verdicts']}개)"
        return {5: unmeasurable, 6: unmeasurable, 7: unmeasurable}

    def met(ok: bool) -> str:
        return "맞음" if ok else "못 미침"

    other_ok = 100 * score["other_false_fail"] <= PASS_TARGETS["other_false_fail_percent"] * score["other_judged"]
    return {
        5: met(score["caught"] >= PASS_TARGETS["caught"]),
        6: met(score["clean_false_fail"] <= PASS_TARGETS["clean_false_fail"]),
        7: met(other_ok) if score["other_judged"] else "잴 수 없음(채점한 판정 0개)",
    }


def criterion_7_detail(score: dict) -> str:
    fails, judged, cells = score["other_false_fail"], score["other_judged"], score["other_cells"]
    detail = f"{fails}/{judged}판정"
    if judged:
        low, high = wilson_interval(fails, judged)
        detail += f" = {percent(fails / judged)}(윌슨 95% 구간 {percent(low)}~{percent(high)})"
    detail += f", {cells}칸. 합격선은 채점한 판정의 {PASS_TARGETS['other_false_fail_percent']}% 이하"
    if cells < COARSE_BELOW_CELLS:
        detail += f". 거친 값(채점하는 pass 칸이 {COARSE_BELOW_CELLS}칸보다 적다)"
    return detail


def recheck_lines(found: dict[str, list[dict]]) -> list[str]:
    def shown(cells: list[dict]) -> str:
        return ", ".join(f"{c['table']} {c['variant']} 글의 {c['criterion']}(답 {c['expected']}, "
                         f"다른 판정 {c['differ']}/{c['judged']})" for c in cells) or "없음"

    lines = [f"- 모든 모델의 판정 가운데 {RECHECK_AT}개 이상이 답지와 다른 칸: {shown(found['all'])}"]
    lines += [f"- {VENDOR_LABELS[vendor]} 판정이 모두 답지와 다른 칸: {shown(cells)}"
              for vendor, cells in found.items() if vendor != "all"]
    return lines


def find(records: list[dict], **fields) -> list[dict]:
    return [r for r in records if all(r["call"].get(key) == value for key, value in fields.items())]


def criterion_1(records: list[dict]) -> dict[str, bool]:
    result = {}
    for model in CANDIDATES:
        mine = find(records, task="a", model=model)
        result[model] = len(mine) == 2 and all(
            r["counts"] and r["counts"]["count_in_range"] and not r["counts"]["unknown_evidence"]
            and not r["counts"]["direct_numbers"]
            for r in mine
        )
    return result


def criterion_3(records: list[dict]) -> dict[str, dict]:
    result = {}
    for model in TASK_MODELS["b"]:
        mine = find(records, task="b", model=model)
        totals = {"texts": sum(1 for r in mine if r["counts"]), "without_claims": 0, "direct_numbers": 0,
                  "direction_mismatches": 0}
        for r in mine:
            if r["counts"]:
                totals["without_claims"] += r["counts"]["without_claims"]
                totals["direct_numbers"] += len(r["counts"]["direct_numbers"])
                totals["direction_mismatches"] += len(r["counts"]["direction_mismatches"])
        totals["met"] = totals["texts"] == 4 and not any(
            totals[name] for name in ("without_claims", "direct_numbers", "direction_mismatches"))
        result[model] = totals
    return result


def editor_judgments(records: list[dict]) -> list[dict]:
    return [{**r["call"], "vendor": MODELS[r["call"]["model"]]["vendor"], "verdict": r["answer"]}
            for r in records if r["call"]["task"] == "c"]


def write_summary(records, planned, stopped, mode, started, answer_key, assumed_total) -> str:
    spent = sum(r["cost_usd"] for r in records)
    lines = [
        f"# 단계 0 작은 시험 결과 ({mode})",
        "",
        f"- 시작: {started}",
        f"- 호출: {len(records)} / {len(planned)}",
        f"- 멈춘 이유: {stopped or '없음(끝까지 돌았다)'}",
        f"- 돌리기 전 추정(가정한 토큰 크기): {money(assumed_total)}달러",
        f"- 실제 토큰으로 더한 값: {money(spent)}달러",
    ]
    if mode == "dry":
        lines.append("- 연습 모드다. 토큰 수와 돈은 가정한 크기를 그대로 넣은 것이다. 잰 값이 아니다.")
    failures: dict[str, int] = {}
    for r in records:
        if r["reply"]["failure"]:
            failures[r["reply"]["failure"]] = failures.get(r["reply"]["failure"], 0) + 1
    lines += [
        f"- 실패: {', '.join(f'{k} {v}번' for k, v in sorted(failures.items())) or '없음'}",
        f"- enum_case_fixed: {sum(r['reply']['enum_case_fixed'] for r in records)}번(실패로 세지 않는다)",
        "",
        "## 합격 기준",
        "",
        "| # | 기준 | 결과 |",
        "|---|---|---|",
    ]
    if find(records, task="a"):
        one = criterion_1(records)
        lines.append(f"| 1 | 후보 모델 하나라도 두 사실표 모두에서 주장 4~10개, 근거 번호가 사실표에 있음, 직접 쓴 숫자 0 | "
                     f"{'맞음' if any(one.values()) else '못 미침'} ({', '.join(f'{m}: {v}' for m, v in one.items())}) |")
    lines.append("| 2 | 사실에서 나오지 않는 주장, 목록마다 1개 이하 | 사용자가 review.md 2-1에서 본다 |")
    if find(records, task="b"):
        for model, totals in criterion_3(records).items():
            lines.append(f"| 3 | {model}: 번호 없는 문장 {totals['without_claims']}, 직접 쓴 숫자 {totals['direct_numbers']}, "
                         f"방향 어긋남 {totals['direction_mismatches']} (받은 글 {totals['texts']}/4) | "
                         f"{'맞음' if totals['met'] else '못 미침'} |")
    lines.append("| 4 | 번호를 단 쉬운 글이 눈에 띄게 어색한가 | 사용자가 review.md 2-2에서 본다 |")
    judgments = editor_judgments(records)
    if judgments:
        for model, score in score_editor(judgments, answer_key).items():
            results = editor_results(score)
            lines.append(f"| 5 | {model}: 잡은 결함 {score['caught']}/{score['planted']} (두 번 모두 탈락) | {results[5]} |")
            lines.append(f"| 6 | {model}: 멀쩡한 글의 잘못된 탈락 {score['clean_false_fail']}/{score['clean_judged']}판정"
                         f", {score['clean_cells']}칸 | {results[6]} |")
            lines.append(f"| 7 | {model}: 심은 글의 다른 기준(답이 pass인 칸)에서 잘못된 탈락 {criterion_7_detail(score)} "
                         f"| {results[7]} |")
            lines.append(f"| - | {model}: 함께 어기는 칸(답이 fail인 다른 기준)을 두 번 모두 탈락으로 잡은 것 "
                         f"{score['overlap_caught']}/{score['overlap_cells']}칸, 채점에서 뺀 칸(답이 either) "
                         f"{score['either_cells']}칸 | 참고 |")
            lines.append(f"| - | {model}: 두 번의 판정이 같은 것 {score['runs_agree']}/{score['runs_compared']}, "
                         f"받지 못한 판정 {score['missing_verdicts']} | 참고 |")
        lines += [
            "",
            "기준 5~7은 작은 시험의 거친 확인이다. 기준 7의 판정은 같은 칸을 두 번 잰 것이고 칸은 글마다 다섯 개씩 "
            "묶여 있어서 서로 독립이 아니다. 실제 구간은 위의 윌슨 구간보다 넓다.",
            "",
            "## 답지를 다시 볼 칸 (합격 기준이 아니다. 답이 either인 칸은 뺐다)",
            "",
            *recheck_lines(cells_to_recheck(judgments, answer_key)),
        ]
    lines += [
        "",
        "## 호출마다",
        "",
        "| # | 일 | 사실표 | 글/판정 | 모델 | 실패 | 들어간 토큰 | 나온 토큰 | 생각 토큰 | 초 | 달러 |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in records:
        call = r["call"]
        detail = " ".join(str(call[k]) for k in ("level", "variant", "run") if call[k])
        usage = r["usage"]
        lines.append(
            f"| {r['number']} | {call['task']} | {call['table']} | {detail} | {call['model']} | "
            f"{r['reply']['failure'] or ''} | {usage['input_tokens']} | {usage['output_tokens']} | "
            f"{usage['thinking_tokens'] if usage['thinking_tokens'] is not None else ''} | "
            f"{r['seconds']:.1f} | {money(r['cost_usd'])} |"
        )
    return "\n".join(lines) + "\n"


def write_before_run(tables: dict[str, Table], glossary: list[dict]) -> list[str]:
    lines = [
        "## 1. 돌리기 전에 읽을 것",
        "",
        "### 1-1. 용어 풀이",
        "",
        "| 용어 | 다른 이름 | 쉬운 풀이 | 전문가 풀이 |",
        "|---|---|---|---|",
    ]
    lines += [f"| {e['term']} | {', '.join(e['aliases'])} | {e['easy']} | {e['expert']} |" for e in glossary]
    lines.append("")
    for number, table in enumerate(tables.values(), start=2):
        lines += [
            f"### 1-{number}. {table.subject}", "",
            "#### 사실표", "", render_facts(table.facts),
            "#### 기준 주장 목록", "", render_claims(table.claims, table.facts),
            "#### 멀쩡한 쉬운 글 (문장 끝의 번호는 그 문장이 옮긴 주장)", "",
            render_text(table.easy, table.facts, "easy", glossary, show_claims=True),
            "#### 멀쩡한 전문가 글", "",
            render_text(table.expert, table.facts, "expert", glossary, show_claims=True),
            "#### 심은 결함 (멀쩡한 글과 다른 곳만)", "",
        ]
        for defect in table.defects:
            lines += [f"**{defect['criterion']}**: {defect['why']}", ""]
            if "claims" in defect:
                old = next(c for c in table.claims.claims if c.id == defect["claims"]["replace"])
                lines += [f"- 주장 {old.id} 전: {fill(old.text, table.facts, 'easy')}",
                          f"- 주장 {old.id} 후: {fill(defect['claims']['with']['text'], table.facts, 'easy')}"]
            for level in ("easy", "expert"):
                if level in defect:
                    name = "쉬운 글" if level == "easy" else "전문가 글"
                    before = " ".join(fill(s, table.facts, level) for s in defect[level]["replace"])
                    after = " ".join(fill(s["text"], table.facts, level) for s in defect[level]["with"])
                    lines += [f"- {name} 전: {before}", f"- {name} 후: {after}"]
            lines.append("")
    return lines


def write_review(records, tables, glossary, seed) -> tuple[str, str]:
    shuffle = random.Random(seed)
    review = ["# 판정지", "", "어느 모델이 썼는지와 어느 글이 번호를 달고 쓴 글인지는 가렸다. 답은 answers.md에 있다. "
              "다 읽기 전에는 열지 않는다.", ""]
    review += write_before_run(tables, glossary)
    answers = ["# 답지", "", f"- 섞은 씨앗(seed): {seed}", ""]
    review += ["## 2. 돌린 뒤에 읽을 것", ""]
    claim_records = [r for r in records if r["call"]["task"] == "a"]
    if claim_records:
        review += ["### 2-1. 주장 목록 (사실에서 나오지 않는 주장에 표시한다. 목록마다 1개 이하가 제안 값)", ""]
        answers += ["## 주장 목록", ""]
        for table in tables.values():
            mine = [r for r in claim_records if r["call"]["table"] == table.name]
            shuffle.shuffle(mine)
            review += [f"#### {table.subject} (사실표는 1절에 있다)", ""]
            for label, r in zip(LIST_LABELS[:len(mine)], mine, strict=True):
                review.append(f"##### 목록 {label}")
                review.append("")
                if r["answer"] is None:
                    review += [f"받지 못했다({r['reply']['failure']}).", ""]
                else:
                    review += [render_claims(ClaimList.model_validate(r["answer"]), table.facts),
                               f"코드가 센 것: {', '.join(r['problems']) or '걸린 것 없음'}", ""]
                answers.append(f"- {table.subject} 목록 {label}: {r['call']['model']}")
        answers.append("")
    text_records = [r for r in records if r["call"]["task"] in ("b", "b_plain")]
    if text_records:
        review += ["### 2-2. 글 (쉬운 글 두 편 가운데 눈에 띄게 어색한 쪽이 있으면 적는다)", ""]
        answers += ["## 글", ""]
        for table in tables.values():
            models = sorted({r["call"]["model"] for r in text_records if r["call"]["table"] == table.name})
            shuffle.shuffle(models)
            review += [f"#### {table.subject}", ""]
            for label, model in zip(GROUP_LABELS[:len(models)], models, strict=True):
                review += [f"##### 묶음 {label}", ""]
                answers.append(f"- {table.subject} 묶음 {label}: {model}")
                pair = find(text_records, table=table.name, model=model, level="easy")
                shuffle.shuffle(pair)
                for number, r in enumerate(pair, start=1):
                    review += [f"###### 쉬운 글 {number}", "", rendered(r, table, glossary, "easy")]
                    answers.append(f"  - 쉬운 글 {number}: {'번호를 달고 쓴 글' if r['call']['task'] == 'b' else '번호 없이 쓴 글'}")
                review += ["더 어색한 쪽(1, 2, 둘이 비슷함): ", ""]
                for r in find(text_records, table=table.name, model=model, level="expert"):
                    review += ["###### 전문가 글", "", rendered(r, table, glossary, "expert")]
        answers.append("")
    return "\n".join(review) + "\n", "\n".join(answers) + "\n"


def rendered(record: dict, table: Table, glossary: list[dict], level: str) -> str:
    if record["answer"] is None:
        return f"받지 못했다({record['reply']['failure']}).\n"
    if record["call"]["task"] == "b_plain":
        text = plain_to_text(PlainText.model_validate(record["answer"]))
    else:
        text = Text.model_validate(record["answer"])
    return render_text(text, table.facts, level, glossary)

