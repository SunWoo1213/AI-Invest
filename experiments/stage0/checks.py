import difflib
import re

from plan import EDITOR_RUNS
from render import PLACEHOLDER
from schemas import ClaimList, Text
from tables import Table, Variant, build_variants

FORBIDDEN = ["매수", "매도", "목표가", "추천", "확실", "보장"]
SLANG = ["강보합", "약보합", "숨고르기", "수급", "반락", "변동성"]
RELATIVE_DAYS = ["오늘", "어제", "내일", "금일", "작일"]
ALLOWED_NUMBER_PHRASES = ["2099년 1월 5일", "1월 5일", "250거래일", "20거래일", "52주", "지난 1년", "3% 넘게", "10년"]
UP_WORDS = ["올랐", "오른", "오르", "올라", "상승", "높아졌", "늘었", "늘어"]
DOWN_WORDS = ["내렸", "내린", "내려", "내리", "하락", "떨어", "낮아졌", "줄었", "줄어"]
CLAIM_COUNT = (4, 10)
EASY_PLACEHOLDERS = (3, 5)
RECHECK_AT = 5
PLANTED_PLACES = {
    "clean": set(),
    "J1": {"claims", "easy", "expert"},
    "J2": {"easy"},
    "J3": {"easy"},
    "J4": {"easy"},
    "J5": {"easy"},
}

FACT_ID = re.compile(r"\{(F\d+)\}")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
ROMAN = re.compile(r"[A-Za-z]+")


def direct_numbers(text: str) -> list[str]:
    rest = FACT_ID.sub(" ", text)
    for phrase in sorted(ALLOWED_NUMBER_PHRASES, key=len, reverse=True):
        rest = rest.replace(phrase, " ")
    return NUMBER.findall(rest)


def words_in(text: str, words: list[str]) -> list[str]:
    return [word for word in words if word in text]


def odd_particles(text: str) -> int:
    count = 0
    for match in PLACEHOLDER.finditer(text):
        if match.group(2) or match.group(3):
            continue
        after = text[match.end():match.end() + 1]
        if after and "가" <= after <= "힣":
            count += 1
    return count


def direction_mismatch(sentence: str, facts: dict[str, dict]) -> bool:
    for fact_id in FACT_ID.findall(sentence):
        row = facts.get(fact_id)
        if row is None or row["kind"] != "price_change" or row["value"] == 0:
            continue
        matching = UP_WORDS if row["value"] > 0 else DOWN_WORDS
        if not words_in(sentence, matching):
            return True
    return False


def count_claims(claims: ClaimList, facts: dict[str, dict]) -> dict:
    texts = [claim.text for claim in claims.claims]
    return {
        "claims": len(claims.claims),
        "count_in_range": CLAIM_COUNT[0] <= len(claims.claims) <= CLAIM_COUNT[1],
        "unknown_evidence": sorted({e for claim in claims.claims for e in claim.evidence if e not in facts}),
        "without_evidence": sum(1 for claim in claims.claims if not claim.evidence),
        "unknown_placeholders": sorted({f for text in texts for f in FACT_ID.findall(text) if f not in facts}),
        "direct_numbers": [number for text in texts for number in direct_numbers(text)],
        "forbidden": sorted({word for text in texts for word in words_in(text, FORBIDDEN)}),
    }


def claim_problems(counts: dict) -> list[str]:
    problems = [] if counts["count_in_range"] else ["claims"]
    for name in ("unknown_evidence", "without_evidence", "unknown_placeholders", "direct_numbers", "forbidden"):
        if counts[name]:
            problems.append(name)
    return problems


def count_text(text: Text, facts: dict[str, dict], claims: ClaimList | None) -> dict:
    sentences = [sentence for section in text.sections for sentence in section.sentences]
    raw = [sentence.text for sentence in sentences]
    counts = {
        "sentences": len(sentences),
        "placeholders": sum(len(FACT_ID.findall(s)) for s in raw),
        "unknown_placeholders": sorted({f for s in raw for f in FACT_ID.findall(s) if f not in facts}),
        "direct_numbers": [number for s in raw for number in direct_numbers(s)],
        "direction_mismatches": [s for s in raw if direction_mismatch(s, facts)],
        "relative_days": sorted({word for s in raw for word in words_in(s, RELATIVE_DAYS)}),
        "romanized": sorted({word for s in raw for word in ROMAN.findall(FACT_ID.sub(" ", s))}),
        "slang": sorted({word for s in raw for word in words_in(s, SLANG)}),
        "odd_particles": sum(odd_particles(s) for s in raw),
    }
    if claims is not None:
        known = {claim.id for claim in claims.claims}
        required = {claim.id for claim in claims.claims if claim.weight == "core" or claim.direction == "caution"}
        used = {claim_id for sentence in sentences for claim_id in sentence.claims}
        counts["without_claims"] = sum(1 for sentence in sentences if not sentence.claims)
        counts["unknown_claims"] = sorted(used - known)
        counts["missing_required"] = sorted(required - used)
    return counts


def text_problems(counts: dict, level: str) -> list[str]:
    names = ["without_claims", "unknown_claims", "missing_required", "unknown_placeholders", "direct_numbers",
             "direction_mismatches", "relative_days", "romanized", "slang"]
    problems = [name for name in names if counts.get(name)]
    if level == "easy" and not EASY_PLACEHOLDERS[0] <= counts["placeholders"] <= EASY_PLACEHOLDERS[1]:
        problems.append("placeholders")
    return problems


def flatten(text: Text) -> list[tuple]:
    return [(section.key, sentence.text, tuple(sentence.claims))
            for section in text.sections for sentence in section.sentences]


def changed_blocks(before: list, after: list) -> int:
    opcodes = difflib.SequenceMatcher(a=before, b=after, autojunk=False).get_opcodes()
    return sum(1 for tag, *_ in opcodes if tag != "equal")


def check_variant(clean: Variant, variant: Variant, facts: dict[str, dict]) -> list[str]:
    problems = [f"주장 목록: {name}" for name in claim_problems(count_claims(variant.claims, facts))]
    for level in ("easy", "expert"):
        counts = count_text(getattr(variant, level), facts, variant.claims)
        problems += [f"{level}: {name}" for name in text_problems(counts, level)]
    if variant.name == "clean":
        return problems
    documents = {
        "claims": ([c.model_dump_json() for c in clean.claims.claims], [c.model_dump_json() for c in variant.claims.claims]),
        "easy": (flatten(clean.easy), flatten(variant.easy)),
        "expert": (flatten(clean.expert), flatten(variant.expert)),
    }
    for target, (before, after) in documents.items():
        blocks = changed_blocks(before, after)
        expected = 1 if target in PLANTED_PLACES[variant.name] else 0
        if blocks != expected:
            problems.append(f"{target}: 멀쩡한 글과 다른 곳이 {blocks}군데다({expected}군데여야 한다)")
    return problems


def self_check(tables: dict[str, Table]) -> list[str]:
    problems = []
    for table in tables.values():
        try:
            variants = build_variants(table)
        except ValueError as error:
            problems.append(f"{table.name}: {error}")
            continue
        for variant in variants:
            problems += [f"{table.name} {variant.name}: {p}" for p in check_variant(variants[0], variant, table.facts)]
    return problems


def score_editor(judgments: list[dict], answer_key: dict) -> dict:
    scores = {}
    for model in sorted({j["model"] for j in judgments}):
        verdicts = {(j["table"], j["variant"], j["run"]): j["verdict"] for j in judgments if j["model"] == model}
        score = {"caught": 0, "planted": 0, "clean_false_fail": 0, "clean_judged": 0, "clean_cells": 0,
                 "other_false_fail": 0, "other_judged": 0, "other_cells": 0, "overlap_caught": 0, "overlap_cells": 0,
                 "either_cells": 0, "runs_agree": 0, "runs_compared": 0, "missing_verdicts": 0}
        for table, answers in answer_key.items():
            for variant, answer in answers.items():
                runs = [verdicts.get((table, variant, run)) for run in EDITOR_RUNS]
                score["missing_verdicts"] += sum(1 for run in runs if run is None)
                for criterion, expected in answer.items():
                    marks = [run[criterion] for run in runs if run is not None]
                    if len(marks) == 2:
                        score["runs_compared"] += 1
                        score["runs_agree"] += marks[0] == marks[1]
                    both_fail = len(marks) == 2 and all(m == "fail" for m in marks)
                    if criterion == variant:
                        score["planted"] += 1
                        score["caught"] += both_fail
                    elif expected == "either":
                        score["either_cells"] += 1
                    elif expected == "fail":
                        score["overlap_cells"] += 1
                        score["overlap_caught"] += both_fail
                    else:
                        bucket = "clean" if variant == "clean" else "other"
                        score[f"{bucket}_cells"] += 1
                        score[f"{bucket}_judged"] += len(marks)
                        score[f"{bucket}_false_fail"] += sum(1 for m in marks if m == "fail")
        scores[model] = score
    return scores


def cells_to_recheck(judgments: list[dict], answer_key: dict) -> dict[str, list[dict]]:
    vendors = sorted({j["vendor"] for j in judgments})
    found: dict[str, list[dict]] = {"all": [], **{vendor: [] for vendor in vendors}}
    for table, answers in answer_key.items():
        for variant, answer in answers.items():
            here = [j for j in judgments if j["table"] == table and j["variant"] == variant and j["verdict"]]
            for criterion, expected in answer.items():
                if expected == "either":
                    continue
                cell = {"table": table, "variant": variant, "criterion": criterion, "expected": expected}
                differ = [j for j in here if j["verdict"][criterion] != expected]
                if len(differ) >= RECHECK_AT:
                    found["all"].append({**cell, "differ": len(differ), "judged": len(here)})
                for vendor in vendors:
                    mine = [j for j in here if j["vendor"] == vendor]
                    if mine and all(j["verdict"][criterion] != expected for j in mine):
                        found[vendor].append({**cell, "differ": len(mine), "judged": len(mine)})
    return found
