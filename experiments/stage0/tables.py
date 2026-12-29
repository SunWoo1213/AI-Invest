import json
from dataclasses import dataclass
from pathlib import Path

from schemas import Claim, ClaimList, Sentence, Text

DATA = Path(__file__).parent / "data"
TABLE_NAMES = ["samsung", "ust10y"]
CRITERIA = ["J1", "J2", "J3", "J4", "J5"]
VARIANT_NAMES = ["clean", *CRITERIA]
KEY_MARKS = ("pass", "fail", "either")


@dataclass
class Variant:
    name: str
    claims: ClaimList
    easy: Text
    expert: Text


@dataclass
class Table:
    name: str
    subject: str
    base_date: str
    facts: dict[str, dict]
    claims: ClaimList
    easy: Text
    expert: Text
    defects: list[dict]


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_table(name: str) -> Table:
    folder = DATA / name
    facts = read_json(folder / "facts.json")
    return Table(
        name=name,
        subject=facts["subject"],
        base_date=facts["base_date"],
        facts={row["id"]: row for row in facts["rows"]},
        claims=ClaimList.model_validate(read_json(folder / "claims.json")),
        easy=Text.model_validate(read_json(folder / "easy.json")),
        expert=Text.model_validate(read_json(folder / "expert.json")),
        defects=read_json(folder / "defects.json")["defects"],
    )


def load_tables() -> dict[str, Table]:
    return {name: load_table(name) for name in TABLE_NAMES}


def load_glossary() -> list[dict]:
    return read_json(DATA / "glossary.json")["terms"]


def answer_key_problems(key: dict) -> list[str]:
    problems = []
    for table in TABLE_NAMES:
        answers = key.get(table, {})
        if sorted(answers) != sorted(VARIANT_NAMES):
            problems.append(f"{table}: 글이 {', '.join(VARIANT_NAMES)}가 아니다")
            continue
        for variant, answer in answers.items():
            if sorted(answer) != CRITERIA:
                problems.append(f"{table} {variant}: 기준이 {', '.join(CRITERIA)}가 아니다")
                continue
            for criterion, mark in answer.items():
                if mark not in KEY_MARKS:
                    problems.append(f"{table} {variant} {criterion}: {mark}는 {', '.join(KEY_MARKS)} 가운데 하나가 아니다")
                elif variant == "clean" and mark != "pass":
                    problems.append(f"{table} {variant} {criterion}: 멀쩡한 글의 답은 pass여야 한다")
                elif criterion == variant and mark != "fail":
                    problems.append(f"{table} {variant} {criterion}: 심은 기준의 답은 fail이어야 한다")
    return problems


def load_answer_key(path: Path = DATA / "answer_key.json") -> dict:
    key = read_json(path)
    problems = answer_key_problems(key)
    if problems:
        raise ValueError("; ".join(problems))
    return {name: key[name] for name in TABLE_NAMES}


def patch_claims(claims: ClaimList, patch: dict) -> ClaimList:
    ids = [claim.id for claim in claims.claims]
    if patch["replace"] not in ids:
        raise ValueError(f"바꿀 주장 {patch['replace']}이 멀쩡한 목록에 없다")
    new = Claim.model_validate(patch["with"])
    return ClaimList(claims=[new if claim.id == patch["replace"] else claim for claim in claims.claims])


def patch_text(text: Text, patch: dict) -> Text:
    old = patch["replace"]
    new = [Sentence.model_validate(sentence) for sentence in patch["with"]]
    for index, section in enumerate(text.sections):
        texts = [sentence.text for sentence in section.sentences]
        for start in range(len(texts) - len(old) + 1):
            if texts[start:start + len(old)] == old:
                sentences = section.sentences[:start] + new + section.sentences[start + len(old):]
                sections = list(text.sections)
                sections[index] = section.model_copy(update={"sentences": sentences})
                return Text(sections=sections)
    raise ValueError(f"바꿀 문장을 멀쩡한 글에서 찾지 못했다: {old[0]}")


def build_variants(table: Table) -> list[Variant]:
    variants = [Variant("clean", table.claims, table.easy, table.expert)]
    for defect in table.defects:
        variants.append(Variant(
            name=defect["criterion"],
            claims=patch_claims(table.claims, defect["claims"]) if "claims" in defect else table.claims,
            easy=patch_text(table.easy, defect["easy"]) if "easy" in defect else table.easy,
            expert=patch_text(table.expert, defect["expert"]) if "expert" in defect else table.expert,
        ))
    return variants
