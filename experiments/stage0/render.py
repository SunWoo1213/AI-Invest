import re

from schemas import ClaimList, Text

BANNER = "시험용으로 지은 값입니다. 실제 사실이 아닙니다."

PLACEHOLDER = re.compile(r"\{(F\d+)\}(?:(이었|였|이라|라)|(으로|로|이|가|은|는|을|를|과|와)(?![가-힣]))?")

SPOKEN_END = {"원": "원", "조 원": "원", "%": "트", "%p": "트", "bp": "피", "일": "일", "주": "주", "위": "위"}

PARTICLE_PAIRS = [("이", "가"), ("은", "는"), ("을", "를"), ("과", "와"), ("이었", "였"), ("이라", "라"), ("으로", "로")]
PARTICLES = {written: pair for pair in PARTICLE_PAIRS for written in pair}

RIEUL = 8

SECTION_ORDER = ["one_line", "numbers", "announcements", "calendar", "unknowns"]
HEADINGS = {
    "easy": {"one_line": "한 줄로", "numbers": "숫자와 그 뜻", "announcements": "같은 날 나온 발표",
             "calendar": "다음에 볼 일정", "unknowns": "이 글이 모르는 것"},
    "expert": {"one_line": "한 줄 총평", "numbers": "수준과 변화", "announcements": "같은 날의 발표",
               "calendar": "일정", "unknowns": "한계"},
}

CLAIM_LABELS = {
    "fact": "사실", "interpretation": "해석",
    "confirmed": "확인됨", "likely": "그럴 것으로 보임", "unknown": "알 수 없음",
    "core": "핵심", "detail": "세부",
    "caution": "조심할 이유", "positive": "좋게 볼 이유", "neutral": "중립",
}


def final_consonant(syllable: str) -> int:
    return (ord(syllable) - 0xAC00) % 28


def choose_particle(written: str, last_syllable: str) -> str:
    after_consonant, after_vowel = PARTICLES[written]
    code = final_consonant(last_syllable)
    if after_consonant == "으로":
        return after_vowel if code in (0, RIEUL) else after_consonant
    return after_consonant if code else after_vowel


def korean_date(value: str) -> str:
    first, _, last = value.partition("~")
    year, month, day = (int(part) for part in first.split("-"))
    shown = f"{year}년 {month}월 {day}일"
    if last:
        shown += f"~{int(last.split('-')[2])}일"
    return shown


def render_value(row: dict, level: str) -> tuple[str, str]:
    value, unit = row["value"], row["unit"]
    if unit == "title":
        return f"「{value}」", value[-1]
    if unit == "time":
        hour, minute = value.split(":")
        return f"{int(hour)}시 {int(minute)}분", "분"
    if unit == "date":
        return korean_date(value), "일"
    if row["kind"] == "price_change":
        value = abs(value)
    if unit == "%p" and level == "expert":
        return f"{round(value * 100)}bp", SPOKEN_END["bp"]
    return f"{value:,}{unit}", SPOKEN_END[unit]


def fill(sentence: str, facts: dict[str, dict], level: str) -> str:
    def put(match: re.Match) -> str:
        fact_id = match.group(1)
        if fact_id not in facts:
            return match.group(0)
        shown, last_syllable = render_value(facts[fact_id], level)
        written = match.group(2) or match.group(3)
        return shown + (choose_particle(written, last_syllable) if written else "")

    return PLACEHOLDER.sub(put, sentence)


def glossary_terms_in(body: str, glossary: list[dict]) -> list[dict]:
    names = sorted(
        ((name, entry) for entry in glossary for name in [entry["term"], *entry["aliases"]]),
        key=lambda pair: len(pair[0]),
        reverse=True,
    )
    taken = [False] * len(body)
    first_seen: dict[str, tuple[int, dict]] = {}
    for name, entry in names:
        start = body.find(name)
        while start != -1:
            span = range(start, start + len(name))
            if not any(taken[i] for i in span):
                for i in span:
                    taken[i] = True
                if entry["term"] not in first_seen or start < first_seen[entry["term"]][0]:
                    first_seen[entry["term"]] = (start, entry)
            start = body.find(name, start + 1)
    return [entry for _, entry in sorted(first_seen.values(), key=lambda pair: pair[0])]


def render_text(text: Text, facts: dict[str, dict], level: str, glossary: list[dict], show_claims: bool = False) -> str:
    lines = [BANNER, ""]
    bodies = []
    for key in SECTION_ORDER:
        sentences = [sentence for section in text.sections if section.key == key for sentence in section.sentences]
        if not sentences:
            continue
        shown = []
        for sentence in sentences:
            filled = fill(sentence.text, facts, level)
            if show_claims:
                filled += f" [{', '.join(sentence.claims)}]"
            shown.append(filled)
        body = " ".join(shown)
        bodies.append(body)
        lines += [f"**{HEADINGS[level][key]}**", "", body, ""]
    terms = glossary_terms_in(" ".join(bodies), glossary)
    if terms:
        lines += ["**용어 풀이**", ""]
        lines += [f"- **{entry['term']}**: {entry[level]}" for entry in terms]
        lines.append("")
    return "\n".join(lines)


def render_claims(claims: ClaimList, facts: dict[str, dict]) -> str:
    lines = [BANNER, "", "| 번호 | 주장 | 근거 | 종류 | 확실한 정도 | 무게 | 방향 |", "|---|---|---|---|---|---|---|"]
    for claim in claims.claims:
        lines.append(
            f"| {claim.id} | {fill(claim.text, facts, 'easy')} | {', '.join(claim.evidence)} | "
            f"{CLAIM_LABELS[claim.kind]} | {CLAIM_LABELS[claim.certainty]} | "
            f"{CLAIM_LABELS[claim.weight]} | {CLAIM_LABELS[claim.direction]} |"
        )
    return "\n".join(lines) + "\n"


def render_facts(facts: dict[str, dict]) -> str:
    lines = [BANNER, "", "| 번호 | 내용 | 값 | 쉬운 글에서 | 전문가 글에서 | 기준 | 관측일 |", "|---|---|---|---|---|---|---|"]
    for row in facts.values():
        lines.append(
            f"| {row['id']} | {row['label']} | {row['value']} {row['unit']} | {render_value(row, 'easy')[0]} | "
            f"{render_value(row, 'expert')[0]} | {row['basis']} | {row['as_of']} |"
        )
    return "\n".join(lines) + "\n"
