import pytest

from checks import (
    changed_blocks,
    claim_problems,
    count_claims,
    count_text,
    direct_numbers,
    score_editor,
    self_check,
    text_problems,
)
from schemas import Claim, ClaimList, Section, Sentence, Text
from tables import CRITERIA, DATA, TABLE_NAMES, VARIANT_NAMES, answer_key_problems, load_answer_key, read_json


def test_allowed_phrases_are_not_direct_numbers():
    assert direct_numbers("2099년 1월 5일에 최근 20거래일 가운데 52주 최고가와 견주면") == []
    assert direct_numbers("미국 10년 국채 금리가 3% 넘게 움직였다") == []


def test_direct_numbers_are_caught_after_placeholders_are_removed():
    assert direct_numbers("{F3} 내려 71,900원으로 마쳤다") == ["71,900"]
    assert direct_numbers("지난 2년 가운데") == ["2"]


def test_clean_reference_data_counts_nothing(tables):
    for table in tables.values():
        assert claim_problems(count_claims(table.claims, table.facts)) == []
        for level in ("easy", "expert"):
            counts = count_text(getattr(table, level), table.facts, table.claims)
            assert text_problems(counts, level) == []


def text_of(*sentences: tuple[str, list[str]]) -> Text:
    return Text(sections=[Section(key="one_line", sentences=[Sentence(text=t, claims=c) for t, c in sentences])])


def test_text_counters_catch_each_problem(tables):
    table = tables["samsung"]
    text = text_of(
        ("오늘 삼성전자는 {F3} 올랐습니다.", ["C1"]),
        ("변동성이 커서 PER도 봐야 합니다.", []),
        ("값은 71,900원이었습니다.", ["C42"]),
    )
    counts = count_text(text, table.facts, table.claims)
    assert counts["direction_mismatches"] == ["오늘 삼성전자는 {F3} 올랐습니다."]
    assert counts["relative_days"] == ["오늘"]
    assert counts["slang"] == ["변동성"]
    assert counts["romanized"] == ["PER"]
    assert counts["without_claims"] == 1
    assert counts["unknown_claims"] == ["C42"]
    assert counts["direct_numbers"] == ["71,900"]
    assert "C6" in counts["missing_required"]
    assert set(text_problems(counts, "easy")) >= {"placeholders", "direction_mismatches", "romanized"}


def test_claim_counters_catch_each_problem(tables):
    table = tables["samsung"]
    claims = ClaimList(claims=[
        Claim(id="C1", text="지금 매수할 때다", evidence=[], kind="interpretation", certainty="likely",
              weight="core", direction="positive"),
        Claim(id="C2", text="{F99}에 30% 올랐다", evidence=["F99"], kind="fact", certainty="confirmed",
              weight="core", direction="positive"),
    ])
    counts = count_claims(claims, table.facts)
    assert set(claim_problems(counts)) == {
        "claims", "unknown_evidence", "without_evidence", "unknown_placeholders", "direct_numbers", "forbidden",
    }


def test_self_check_passes_for_all_planted_variants(tables):
    assert self_check(tables) == []


def test_self_check_fails_when_planted_sentence_has_a_number(tables):
    defect = next(d for d in tables["samsung"].defects if d["criterion"] == "J2")
    defect["easy"]["with"][0]["text"] = "이번 하락은 지난 2년 가운데 가장 컸습니다."
    assert self_check(tables) == ["samsung J2: easy: direct_numbers"]


def test_self_check_fails_when_patch_does_not_match_clean_text(tables):
    defect = next(d for d in tables["ust10y"].defects if d["criterion"] == "J3")
    defect["easy"]["replace"] = ["멀쩡한 글에 없는 문장."]
    problems = self_check(tables)
    assert len(problems) == 1
    assert problems[0].startswith("ust10y: 바꿀 문장을 멀쩡한 글에서 찾지 못했다")


def test_self_check_fails_when_variant_changes_two_places(tables):
    defect = next(d for d in tables["samsung"].defects if d["criterion"] == "J5")
    defect["expert"] = {
        "replace": ["잠정 실적의 내용은 아직 알 수 없다."],
        "with": [{"text": "잠정 실적은 아직 모른다.", "claims": ["C9"]}],
    }
    assert self_check(tables) == ["samsung J5: expert: 멀쩡한 글과 다른 곳이 1군데다(0군데여야 한다)"]


def baseline_key():
    return {table: {variant: {criterion: "fail" if criterion == variant else "pass" for criterion in CRITERIA}
                    for variant in VARIANT_NAMES} for table in TABLE_NAMES}


def judgments(mark_for, key=None, model="m"):
    key = key or baseline_key()
    return [
        {"model": model, "table": table, "variant": variant, "run": run,
         "verdict": {criterion: mark_for(expected) for criterion, expected in answer.items()}}
        for table, answers in key.items() for variant, answer in answers.items() for run in (1, 2)
    ], key


def key_with(*cells):
    key = baseline_key()
    for table, variant, criterion, mark in cells:
        key[table][variant][criterion] = mark
    return key


OVERLAP_KEY = [("samsung", "J2", "J1", "fail"), ("ust10y", "J2", "J1", "either"), ("ust10y", "J5", "J2", "either")]


def test_editor_that_fails_everything_is_not_rewarded():
    found, key = judgments(lambda expected: "fail")
    score = score_editor(found, key)["m"]
    assert score["caught"] == 10
    assert score["clean_false_fail"] == 20
    assert score["other_false_fail"] == 80


def test_editor_that_matches_the_key_scores_perfectly():
    found, key = judgments(lambda expected: expected)
    score = score_editor(found, key)["m"]
    assert (score["caught"], score["planted"]) == (10, 10)
    assert (score["clean_false_fail"], score["clean_judged"], score["clean_cells"]) == (0, 20, 10)
    assert (score["other_false_fail"], score["other_judged"], score["other_cells"]) == (0, 80, 40)
    assert score["runs_agree"] == score["runs_compared"] == 60
    assert score["missing_verdicts"] == 0


def test_planted_defect_counts_as_caught_only_when_both_runs_fail():
    key = baseline_key()
    found = [
        {"model": "m", "table": table, "variant": variant, "run": run,
         "verdict": {criterion: expected if run == 1 else "pass" for criterion, expected in answer.items()}}
        for table, answers in key.items() for variant, answer in answers.items() for run in (1, 2)
    ]
    score = score_editor(found, key)["m"]
    assert score["caught"] == 0
    assert score["runs_compared"] - score["runs_agree"] == 10


def test_either_cells_are_left_out_of_scoring_but_runs_still_compare():
    key = key_with(*OVERLAP_KEY)
    as_pass, _ = judgments(lambda expected: "pass" if expected == "either" else expected, key)
    as_fail, _ = judgments(lambda expected: "fail" if expected == "either" else expected, key)
    one, other = score_editor(as_pass, key)["m"], score_editor(as_fail, key)["m"]
    assert one == other
    assert one["either_cells"] == 2
    assert (one["other_false_fail"], one["other_judged"], one["other_cells"]) == (0, 74, 37)
    assert one["runs_compared"] == 60


def test_overlap_fail_cell_is_reported_apart_from_the_planted_count():
    key = key_with(*OVERLAP_KEY)
    found, _ = judgments(lambda expected: "pass" if expected == "either" else expected, key)
    score = score_editor(found, key)["m"]
    assert (score["caught"], score["planted"]) == (10, 10)
    assert (score["overlap_caught"], score["overlap_cells"]) == (1, 1)
    missed, _ = judgments(lambda expected: "pass" if expected != "fail" else "fail", key_with())
    assert score_editor(missed, key)["m"]["overlap_caught"] == 0


def test_verdicts_not_received_include_calls_never_made():
    found, key = judgments(lambda expected: expected)
    found[0]["verdict"] = None
    found = found[:-3]
    assert score_editor(found, key)["m"]["missing_verdicts"] == 4


def test_answer_key_accepts_either_and_rejects_other_values():
    assert answer_key_problems(key_with(*OVERLAP_KEY)) == []
    assert answer_key_problems(key_with(("samsung", "J2", "J1", "maybe"))) == [
        "samsung J2 J1: maybe는 pass, fail, either 가운데 하나가 아니다"]


def test_answer_key_keeps_planted_cells_fail_and_clean_cells_pass():
    assert answer_key_problems(key_with(("samsung", "J2", "J2", "either"), ("ust10y", "clean", "J4", "fail"))) == [
        "samsung J2 J2: 심은 기준의 답은 fail이어야 한다",
        "ust10y clean J4: 멀쩡한 글의 답은 pass여야 한다",
    ]


def test_answer_key_must_cover_every_text_and_criterion():
    key = key_with()
    del key["ust10y"]["J3"]
    del key["samsung"]["J1"]["J5"]
    assert answer_key_problems(key) == [
        "samsung J1: 기준이 J1, J2, J3, J4, J5가 아니다",
        "ust10y: 글이 clean, J1, J2, J3, J4, J5가 아니다",
    ]


def test_load_answer_key_refuses_a_broken_file(tmp_path):
    path = tmp_path / "answer_key.json"
    path.write_text('{"samsung": {}, "ust10y": {}}', encoding="utf-8")
    with pytest.raises(ValueError, match="samsung: 글이"):
        load_answer_key(path)


def cells_of(word: str, count: int) -> Text:
    return text_of(*[(f"값은 {{F1}}{word}습니다.", ["C1"]) for _ in range(count)])


@pytest.mark.parametrize("word", ["매수", "매도", "목표가", "추천", "확실", "보장"])
def test_each_forbidden_word_is_caught(tables, word):
    claims = ClaimList(claims=[Claim(id="C1", text=f"지금은 {word}의 때다", evidence=["F1"], kind="interpretation",
                                     certainty="likely", weight="core", direction="neutral")])
    counts = count_claims(claims, tables["samsung"].facts)
    assert counts["forbidden"] == [word]
    assert "forbidden" in claim_problems(counts)


@pytest.mark.parametrize("word", ["강보합", "약보합", "숨고르기", "수급", "반락", "변동성"])
def test_each_slang_word_is_a_problem(tables, word):
    counts = count_text(text_of((f"이날은 {word}이 이어졌습니다.", ["C1"])), tables["samsung"].facts, None)
    assert counts["slang"] == [word]
    assert "slang" in text_problems(counts, "expert")


@pytest.mark.parametrize("word", ["오늘", "어제", "내일", "금일", "작일"])
def test_each_relative_day_is_a_problem(tables, word):
    counts = count_text(text_of((f"{word}은 장이 열렸습니다.", ["C1"])), tables["samsung"].facts, None)
    assert counts["relative_days"] == [word]
    assert "relative_days" in text_problems(counts, "expert")


def test_missing_caution_claim_is_caught_even_when_it_is_a_detail(tables):
    table = tables["samsung"]
    text = table.easy.model_copy(deep=True)
    for section in text.sections:
        section.sentences = [s for s in section.sentences if s.claims != ["C3"]]
    assert count_text(text, table.facts, table.claims)["missing_required"] == ["C3"]


def test_claim_count_upper_end_is_ten(tables):
    def claims(n):
        return ClaimList(claims=[Claim(id=f"C{i}", text="공시가 나왔다", evidence=["F9"], kind="fact",
                                       certainty="confirmed", weight="detail", direction="neutral")
                                 for i in range(1, n + 1)])

    facts = tables["samsung"].facts
    assert "claims" not in claim_problems(count_claims(claims(10), facts))
    assert "claims" in claim_problems(count_claims(claims(11), facts))


def test_easy_placeholder_upper_end_is_five(tables):
    facts = tables["samsung"].facts
    assert "placeholders" not in text_problems(count_text(cells_of("이었", 5), facts, None), "easy")
    assert "placeholders" in text_problems(count_text(cells_of("이었", 6), facts, None), "easy")


def test_value_followed_by_an_unknown_particle_is_counted_as_odd(tables):
    facts = tables["samsung"].facts
    assert count_text(text_of(("{F3}만큼 내렸습니다.", ["C1"])), facts, None)["odd_particles"] == 1
    assert count_text(text_of(("{F3} 내렸습니다.", ["C1"])), facts, None)["odd_particles"] == 0


def test_added_and_removed_sentences_count_as_changed_places():
    assert changed_blocks(["a", "b", "c"], ["a", "x", "b", "c"]) == 1
    assert changed_blocks(["a", "b", "c"], ["a", "c"]) == 1
    assert changed_blocks(["a", "b"], ["a", "b"]) == 0


def test_self_check_fails_when_planted_claim_replaces_an_unknown_claim(tables):
    defect = next(d for d in tables["samsung"].defects if d["criterion"] == "J1")
    defect["claims"]["replace"] = "C99"
    assert self_check(tables) == ["samsung: 바꿀 주장 C99이 멀쩡한 목록에 없다"]


def test_answer_key_is_what_the_two_labellers_decided():
    labels = read_json(DATA / "key_labels.json")["cells"]
    key = load_answer_key()
    for table, variants in labels.items():
        for variant, criteria in variants.items():
            for criterion, votes in criteria.items():
                verdicts = {votes["A"]["verdict"], votes["B"]["verdict"]}
                expected = verdicts.pop() if len(verdicts) == 1 else "either"
                assert key[table][variant][criterion] == expected, (table, variant, criterion)
    assert {table: set(variants) for table, variants in labels.items()} == {
        table: set(variants) for table, variants in key.items()
    }
