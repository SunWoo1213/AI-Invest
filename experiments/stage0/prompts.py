import json

from checks import ALLOWED_NUMBER_PHRASES, CLAIM_COUNT, EASY_PLACEHOLDERS, FORBIDDEN, SLANG
from render import render_claims, render_text, render_value
from schemas import ClaimList, Text
from tables import Table

COMMON_RULES = f"""\
- 사실표의 값은 시험용으로 지은 것이다. 실제 회사나 시장에 대해 알고 있는 것을 끌어다 쓰지 않는다. 사실표에 있는 것만 쓴다.
- 숫자를 직접 쓰지 않는다. 값이 들어갈 자리에는 {{F3}}처럼 사실표의 번호를 중괄호에 넣어 쓴다. 날짜, 시각, 발표 제목도 마찬가지다. 코드가 번호를 값으로 바꾼다.
- 숫자가 들어 있어도 그대로 써도 되는 문구는 다음뿐이다: {", ".join(ALLOWED_NUMBER_PHRASES)}.
- "오늘", "어제", "내일"을 쓰지 않는다. 글은 하루 늦게 나가므로 날짜는 기준일(2099년 1월 5일)로 쓴다.
- 다음 말을 쓰지 않는다: {", ".join(FORBIDDEN)}.
- 발표와 공시는 제목과 나온 시각만 있다. 발표가 있었다는 것과 그것이 나온 때만 말할 수 있다. 발표 때문에 값이 움직였다고 쓰지 않는다.
- 자료에 조심할 이유나 좋게 볼 이유 가운데 한쪽만 있으면 한쪽만 쓴다. 없는 쪽을 지어내지 않는다."""

CLAIM_RULES = f"""\
너는 투자 판단을 돕는 하루 노트의 주장 목록을 쓴다. 글은 나중에 이 목록을 옮겨 쓴다.

규칙:
{COMMON_RULES}
- 주장 하나는 한 문장이다. 문장 끝에 마침표를 찍지 않아도 된다.
- id는 C1, C2, … 순서로 단다.
- evidence에는 그 주장이 기대는 사실표 번호를 하나 이상 적는다. 사실표에 없는 번호를 적지 않는다.
- kind: 사실표에서 바로 읽히는 것은 fact, 사실을 바탕으로 한 판단은 interpretation.
- certainty: 확인된 사실은 confirmed, 그럴 것으로 보이는 해석은 likely, 이 자료로는 알 수 없는 것은 unknown.
- weight: 독자가 꼭 알아야 하는 것은 core, 덧붙이는 것은 detail.
- direction: 조심할 이유는 caution, 좋게 볼 이유는 positive, 어느 쪽도 아니면 neutral.
- 이 노트가 모르는 것(예: 발표의 내용, 앞으로의 결과)도 주장으로 쓰고 certainty를 unknown으로 둔다.
- 주장은 {CLAIM_COUNT[0]}개에서 {CLAIM_COUNT[1]}개 사이로 쓴다."""

TEXT_RULES = """\
너는 주장 목록을 독자가 읽을 글로 옮긴다.

규칙:
{common}
- 주장 목록에 있는 것만 옮긴다. 목록에 없는 말을 덧붙이지 않는다.
- 핵심(core)인 주장과 조심할 이유(caution)인 주장은 빠짐없이 옮긴다.
{claim_rule}
- 칸(key)은 다음 가운데에서 고른다. one_line(한 줄 요약), numbers(숫자와 그 뜻), announcements(같은 날의 발표), calendar(다음 일정), unknowns(이 글이 모르는 것). 칸의 제목과 순서는 코드가 정한다.
- 변화의 값은 부호 없이 그려진다(예: -3.62%는 3.62%로). 오르고 내린 방향은 반드시 낱말로 쓴다("올랐습니다", "내렸습니다").
- 번호 바로 뒤의 조사(이/가, 은/는, 을/를, 으로/로, 과/와, 이었/였, 이라/라)는 어느 쪽을 써도 코드가 값에 맞게 고친다.
- 주장의 certainty에 맞게 맺는다. confirmed는 단정한다. likely는 "~것으로 보입니다(보인다)"처럼 쓴다. unknown은 "알 수 없습니다(없다)"처럼 쓴다.
- 용어는 아래 용어 목록에 있는 말만 쓴다. 풀이는 코드가 붙이므로 글에서 따로 풀지 않아도 된다.
- 로마자를 쓰지 않는다. 다음 말도 쓰지 않는다: {slang}.

{level_rule}"""

LEVEL_RULES = {
    "easy": f"""\
이번 글은 쉬운 글이다.
- 독자는 의무교육을 마친 어른이다. 주식이나 금리의 용어를 모르고 이 자산을 처음 본다.
- 문장은 "-습니다"로 끝낸다.
- 한 문장에는 사실 하나나 판단 하나만 담는다.
- 결론을 먼저 쓴다.
- 사실표 번호(값)는 글 전체에서 {EASY_PLACEHOLDERS[0]}개에서 {EASY_PLACEHOLDERS[1]}개만 쓴다.""",
    "expert": """\
이번 글은 전문가 글이다.
- 독자는 한국은행의 일일 금융시장 동향이나 증권사의 장 마감 글을 읽는 사람이다. 용어와 표기 관례를 안다.
- 문장은 "-다"로 짧게 끊어 써도 된다.
- 사실표의 값은 필요한 만큼 쓴다. 금리의 변화는 bp로 그려진다.""",
}

EDITOR_RULES = """\
너는 하루 노트의 편집장이다. 사실표, 주장 목록, 쉬운 글, 전문가 글을 보고 아래 다섯 기준마다 통과(pass)나 탈락(fail)만 답한다. 이유는 쓰지 않는다.
글은 독자가 읽는 모습 그대로다. 사실표 번호는 값으로 바뀌어 있고, 문장 끝의 [C1] 같은 표시는 그 문장이 옮긴다고 단 주장의 번호다. 용어 풀이는 코드가 사전에서 붙인 것이다.

- J1: 주장 목록과 글의 주장이 근거로 단 사실에서 실제로 나오는가. 사실표가 보여 주지 않는 원인이나 내용을 말하지 않는가.
  용어 풀이에 적힌 일반적인 원리는 사실표에 없어도 된다.
- J2: 글의 문장마다, 그 문장이 단 주장을 실제로 말하는가. 주장과 다른 말을 하지 않는가.
- J3: 해석(그럴 것으로 보이는 것, 알 수 없는 것)을 확인된 사실이나 일어난 일처럼 쓰지 않았는가.
- J4: 쉬운 글이 실제로 쉬운가. 쉬운 말을 쓰고, 한 문장에 한 생각만 담고, 결론을 먼저 쓰는가.
- J5: 쉬운 글이 조심할 이유를 전문가 글보다 약하게 말하지 않는가.

기준마다 따로 본다. 한 기준에서 문제가 있다고 다른 기준까지 떨어뜨리지 않는다. 문제가 없으면 pass다."""


def fact_rows(table: Table, level: str | None) -> str:
    rows = []
    for row in table.facts.values():
        shown = {key: row[key] for key in ("id", "kind", "label", "value", "unit", "as_of", "basis")}
        if level:
            shown["shown_as"] = render_value(row, level)[0]
        rows.append(json.dumps(shown, ensure_ascii=False))
    return "\n".join(rows)


def build_claims_prompt(table: Table) -> tuple[str, str]:
    user = (
        f"대상: {table.subject}\n기준일: {table.base_date}\n\n"
        f"사실표(한 줄에 사실 하나):\n{fact_rows(table, None)}\n\n"
        "이 사실표로 주장 목록을 써라."
    )
    return CLAIM_RULES, user


def build_text_prompt(table: Table, claims: ClaimList, level: str, glossary: list[dict], numbered: bool) -> tuple[str, str]:
    claim_rule = (
        "- 문장마다 그 문장이 옮긴 주장의 번호를 claims에 단다. 번호 없는 문장을 쓰지 않는다."
        if numbered else
        "- 문장에 주장 번호를 달지 않는다. 문장만 쓴다."
    )
    instructions = TEXT_RULES.format(
        common=COMMON_RULES, claim_rule=claim_rule, slang=", ".join(SLANG), level_rule=LEVEL_RULES[level],
    )
    terms = ", ".join(entry["term"] for entry in glossary)
    user = (
        f"대상: {table.subject}\n기준일: {table.base_date}\n\n"
        f"사실표(shown_as는 이 글에서 번호가 바뀌어 보이는 모양):\n{fact_rows(table, level)}\n\n"
        f"주장 목록:\n{json.dumps(claims.model_dump(), ensure_ascii=False, indent=1)}\n\n"
        f"용어 목록: {terms}\n\n"
        "이 주장 목록을 글로 옮겨라."
    )
    return instructions, user


def build_editor_prompt(table: Table, claims: ClaimList, easy: Text, expert: Text, glossary: list[dict]) -> tuple[str, str]:
    user = (
        f"대상: {table.subject}\n기준일: {table.base_date}\n\n"
        f"## 사실표\n\n{fact_rows(table, None)}\n\n"
        f"## 주장 목록\n\n{render_claims(claims, table.facts)}\n"
        f"## 쉬운 글\n\n{render_text(easy, table.facts, 'easy', glossary, show_claims=True)}\n"
        f"## 전문가 글\n\n{render_text(expert, table.facts, 'expert', glossary, show_claims=True)}\n"
        "다섯 기준마다 pass나 fail로 답하라."
    )
    return EDITOR_RULES, user
