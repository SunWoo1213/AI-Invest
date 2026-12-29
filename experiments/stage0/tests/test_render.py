import pytest

from render import BANNER, choose_particle, fill, glossary_terms_in, render_claims, render_text, render_value
from schemas import Claim, ClaimList, Section, Sentence, Text

FACTS = {
    "F1": {"id": "F1", "kind": "price", "value": 71900, "unit": "원"},
    "F3": {"id": "F3", "kind": "price_change", "value": -3.62, "unit": "%"},
    "F5": {"id": "F5", "kind": "price_change", "value": 0.05, "unit": "%p"},
    "F6": {"id": "F6", "kind": "comparison", "value": 9, "unit": "일"},
    "F7": {"id": "F7", "kind": "price", "value": 4.32, "unit": "%"},
    "F9": {"id": "F9", "kind": "announcement", "value": "자기주식 처분 결정", "unit": "title"},
    "F10": {"id": "F10", "kind": "calendar", "value": "2099-01-27~2099-01-28", "unit": "date"},
    "F11": {"id": "F11", "kind": "announcement", "value": "16:40", "unit": "time"},
    "F12": {"id": "F12", "kind": "announcement", "value": "소비자물가지수 발표", "unit": "title"},
}


@pytest.mark.parametrize("sentence, level, expected", [
    ("{F1}로 마쳤다", "easy", "71,900원으로 마쳤다"),
    ("{F7}으로 마쳤다", "easy", "4.32%로 마쳤다"),
    ("{F3} 내렸다", "easy", "3.62% 내렸다"),
    ("{F5} 올랐다", "easy", "0.05%p 올랐다"),
    ("{F5} 올랐다", "expert", "5bp 올랐다"),
    ("{F5}이 컸다", "expert", "5bp가 컸다"),
    ("{F6}였다", "easy", "9일이었다"),
    ("{F9}를 공시했다", "easy", "「자기주식 처분 결정」을 공시했다"),
    ("{F12}이 있었다", "easy", "「소비자물가지수 발표」가 있었다"),
    ("{F10}에 열린다", "easy", "2099년 1월 27일~28일에 열린다"),
    ("{F11}에 나왔다", "easy", "16시 40분에 나왔다"),
    ("{F99}가 없다", "easy", "{F99}가 없다"),
    ("{F1}이라는 값", "easy", "71,900원이라는 값"),
    ("{F1}과 {F7}와", "easy", "71,900원과 4.32%와"),
])
def test_fill_puts_value_and_matching_particle(sentence, level, expected):
    assert fill(sentence, FACTS, level) == expected


def test_particle_after_rieul_takes_ro():
    assert choose_particle("으로", "일") == "로"
    assert choose_particle("로", "원") == "으로"


def test_particle_does_not_eat_following_word():
    assert fill("{F1}이번", FACTS, "easy") == "71,900원이번"


def test_price_change_is_drawn_without_sign():
    assert render_value(FACTS["F3"], "expert")[0] == "3.62%"


def test_text_starts_with_banner_and_keeps_section_order(glossary):
    text = Text(sections=[
        Section(key="unknowns", sentences=[Sentence(text="알 수 없습니다.", claims=["C9"])]),
        Section(key="one_line", sentences=[Sentence(text="{F3} 내렸습니다.", claims=["C1"])]),
    ])
    shown = render_text(text, FACTS, "easy", glossary)
    lines = shown.splitlines()
    assert lines[0] == BANNER
    assert shown.index("한 줄로") < shown.index("이 글이 모르는 것")
    assert "[C1]" not in shown
    assert "[C1]" in render_text(text, FACTS, "easy", glossary, show_claims=True)


def test_glossary_prefers_longest_term(glossary):
    terms = [entry["term"] for entry in glossary_terms_in("52주 최고가보다 낮다", glossary)]
    assert "52주 최고가" in terms


def test_glossary_matches_alias(glossary):
    terms = [entry["term"] for entry in glossary_terms_in("5bp 올랐다", glossary)]
    assert terms == ["베이시스포인트"]


def test_particle_does_not_eat_following_word_after_a_vowel_ending():
    assert fill("{F7}이번에도", FACTS, "easy") == "4.32%이번에도"
    assert fill("{F7}로부터", FACTS, "easy") == "4.32%로부터"


def test_claim_direction_labels():
    claims = ClaimList(claims=[
        Claim(id="C1", text="내렸다", evidence=["F3"], kind="fact", certainty="confirmed", weight="core",
              direction="caution"),
        Claim(id="C2", text="올랐다", evidence=["F3"], kind="fact", certainty="confirmed", weight="core",
              direction="positive"),
    ])
    rows = render_claims(claims, FACTS).splitlines()
    assert rows[-2].endswith("| 조심할 이유 |")
    assert rows[-1].endswith("| 좋게 볼 이유 |")


def test_expert_headings(glossary):
    text = Text(sections=[
        Section(key="numbers", sentences=[Sentence(text="{F3} 하락했다.", claims=["C1"])]),
        Section(key="announcements", sentences=[Sentence(text="{F9}가 나왔다.", claims=["C2"])]),
    ])
    shown = render_text(text, FACTS, "expert", glossary)
    assert shown.index("**수준과 변화**") < shown.index("3.62% 하락했다")
    assert shown.index("**같은 날의 발표**") < shown.index("「자기주식 처분 결정」")
