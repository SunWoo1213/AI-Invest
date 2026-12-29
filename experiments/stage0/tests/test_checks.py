from checks import (
    claim_problems,
    count_claims,
    count_text,
    direct_numbers,
    score_editor,
    self_check,
    text_problems,
)
from schemas import Claim, ClaimList, Section, Sentence, Text
from tables import load_answer_key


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


def judgments(mark_for):
    key = load_answer_key()
    return [
        {"model": "m", "table": table, "variant": variant, "run": run,
         "verdict": {criterion: mark_for(expected) for criterion, expected in answer.items()}}
        for table, answers in key.items() for variant, answer in answers.items() for run in (1, 2)
    ], key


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
    assert (score["clean_false_fail"], score["clean_judged"]) == (0, 20)
    assert (score["other_false_fail"], score["other_judged"]) == (0, 80)
    assert score["runs_agree"] == score["runs_compared"] == 60


def test_planted_defect_counts_as_caught_only_when_both_runs_fail():
    key = load_answer_key()
    found = [
        {"model": "m", "table": table, "variant": variant, "run": run,
         "verdict": {criterion: expected if run == 1 else "pass" for criterion, expected in answer.items()}}
        for table, answers in key.items() for variant, answer in answers.items() for run in (1, 2)
    ]
    score = score_editor(found, key)["m"]
    assert score["caught"] == 0
    assert score["runs_compared"] - score["runs_agree"] == 10
