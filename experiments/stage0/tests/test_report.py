import pytest

from checks import cells_to_recheck, score_editor
from report import criterion_1, criterion_7_detail, editor_results, recheck_lines, wilson_interval
from tables import load_answer_key
from tests.test_checks import OVERLAP_KEY, judgments, key_with

FOLLOW_KEY = {
    "key": lambda expected: "pass" if expected == "either" else expected,
    "key, either as fail": lambda expected: "fail" if expected == "either" else expected,
}


@pytest.mark.parametrize("key", [None, "overlap"], ids=["file key", "key with either and overlap"])
@pytest.mark.parametrize("judge", FOLLOW_KEY.values(), ids=FOLLOW_KEY.keys())
def test_judge_that_follows_the_key_meets_criteria_5_to_7(key, judge):
    found, key = judgments(judge, key_with(*OVERLAP_KEY) if key else load_answer_key())
    assert editor_results(score_editor(found, key)["m"]) == {5: "맞음", 6: "맞음", 7: "맞음"}


@pytest.mark.parametrize("key", [None, "overlap"], ids=["file key", "key with either and overlap"])
def test_judge_that_always_passes_misses_criterion_5(key):
    found, key = judgments(lambda expected: "pass", key_with(*OVERLAP_KEY) if key else load_answer_key())
    assert editor_results(score_editor(found, key)["m"]) == {5: "못 미침", 6: "맞음", 7: "맞음"}


@pytest.mark.parametrize("key", [None, "overlap"], ids=["file key", "key with either and overlap"])
def test_judge_that_always_fails_misses_criteria_6_and_7(key):
    found, key = judgments(lambda expected: "fail", key_with(*OVERLAP_KEY) if key else load_answer_key())
    assert editor_results(score_editor(found, key)["m"]) == {5: "맞음", 6: "못 미침", 7: "못 미침"}


def score(**fields):
    base = {"caught": 10, "planted": 10, "clean_false_fail": 0, "clean_judged": 20, "clean_cells": 10,
            "other_false_fail": 0, "other_judged": 80, "other_cells": 40, "missing_verdicts": 0}
    return {**base, **fields}


def test_pass_lines_of_criteria_5_and_6():
    assert editor_results(score(caught=8))[5] == "맞음"
    assert editor_results(score(caught=7))[5] == "못 미침"
    assert editor_results(score(clean_false_fail=1))[6] == "못 미침"


def test_criterion_7_is_a_rate_of_scored_judgments_up_to_ten_percent():
    assert editor_results(score(other_false_fail=8, other_judged=80))[7] == "맞음"
    assert editor_results(score(other_false_fail=9, other_judged=80))[7] == "못 미침"
    assert editor_results(score(other_false_fail=5, other_judged=54))[7] == "맞음"
    assert editor_results(score(other_false_fail=6, other_judged=54))[7] == "못 미침"


def test_criterion_7_cannot_be_measured_without_scored_judgments():
    assert editor_results(score(other_false_fail=0, other_judged=0, other_cells=0))[7] == "잴 수 없음(채점한 판정 0개)"


def test_any_missing_verdict_makes_criteria_5_to_7_unmeasurable():
    found, key = judgments(lambda expected: "pass")
    found = found[:-1]
    results = editor_results(score_editor(found, key)["m"])
    assert results == {n: "잴 수 없음(받지 못한 판정 1개)" for n in (5, 6, 7)}


@pytest.mark.parametrize("hits, total, low, high", [(5, 54, 4.0, 19.9), (8, 80, 5.2, 18.5), (2, 27, 2.1, 23.4)])
def test_wilson_interval_matches_the_plans_values(hits, total, low, high):
    found = wilson_interval(hits, total)
    assert (round(100 * found[0], 1), round(100 * found[1], 1)) == (low, high)


def test_wilson_interval_stays_between_zero_and_one():
    assert wilson_interval(0, 80)[0] == 0.0
    assert wilson_interval(80, 80)[1] == pytest.approx(1.0)


def test_criterion_7_shows_judgments_cells_rate_and_interval():
    detail = criterion_7_detail(score(other_false_fail=8, other_judged=80, other_cells=40))
    assert detail == "8/80판정 = 10.0%(윌슨 95% 구간 5.2%~18.5%), 40칸. 합격선은 채점한 판정의 10% 이하"


def test_criterion_7_is_marked_coarse_below_fifteen_pass_cells():
    assert "거친 값" not in criterion_7_detail(score(other_judged=30, other_cells=15))
    assert "거친 값(채점하는 pass 칸이 15칸보다 적다)" in criterion_7_detail(score(other_judged=28, other_cells=14))


def three_editors(mark_for_cell):
    key = key_with(*OVERLAP_KEY)
    found = []
    for model, vendor in (("claude-haiku-5-5", "anthropic"), ("gpt-6-luna", "openai"),
                          ("claude-sonnet-5-6", "anthropic")):
        mine, _ = judgments(lambda expected: "pass" if expected == "either" else expected, key, model)
        for j in mine:
            j["vendor"] = vendor
            for criterion in j["verdict"]:
                j["verdict"][criterion] = mark_for_cell(j, criterion)
        found += mine
    return found, key


def flip(j, criterion):
    return "pass" if j["verdict"][criterion] == "fail" else "fail"


def test_cells_where_five_of_six_judgments_differ_are_listed():
    def mark(j, criterion):
        cell = (j["table"], j["variant"], criterion)
        if cell == ("samsung", "J3", "J4") and not (j["model"] == "gpt-6-luna" and j["run"] == 1):
            return flip(j, criterion)
        if cell == ("samsung", "J4", "J4") and j["run"] == 1:
            return flip(j, criterion)
        return j["verdict"][criterion]

    found = cells_to_recheck(*three_editors(mark))
    assert [(c["table"], c["variant"], c["criterion"], c["differ"]) for c in found["all"]] == [
        ("samsung", "J3", "J4", 5)]
    assert found["openai"] == []
    assert [(c["variant"], c["criterion"]) for c in found["anthropic"]] == [("J3", "J4")]


def test_cells_where_one_vendor_differs_every_time_are_listed_per_vendor():
    def mark(j, criterion):
        if (j["table"], j["variant"], criterion) == ("ust10y", "J1", "J3") and j["vendor"] == "openai":
            return flip(j, criterion)
        if (j["table"], j["variant"], criterion) == ("ust10y", "J4", "J5") and j["vendor"] == "anthropic":
            return flip(j, criterion)
        return j["verdict"][criterion]

    found = cells_to_recheck(*three_editors(mark))
    assert found["all"] == []
    assert [(c["variant"], c["criterion"], c["judged"]) for c in found["openai"]] == [("J1", "J3", 2)]
    assert [(c["variant"], c["criterion"], c["judged"]) for c in found["anthropic"]] == [("J4", "J5", 4)]


def test_either_cells_are_never_listed_for_recheck():
    found = cells_to_recheck(*three_editors(flip))
    listed = {(c["table"], c["variant"], c["criterion"]) for group in found.values() for c in group}
    assert ("ust10y", "J2", "J1") not in listed
    assert ("ust10y", "J5", "J2") not in listed
    assert len(found["all"]) == 58


def test_recheck_lines_name_the_vendors():
    lines = recheck_lines({"all": [], "openai": [{"table": "ust10y", "variant": "J1", "criterion": "J3",
                                                  "expected": "pass", "differ": 2, "judged": 2}], "anthropic": []})
    assert lines == [
        "- 모든 모델의 판정 가운데 5개 이상이 답지와 다른 칸: 없음",
        "- GPT 판정이 모두 답지와 다른 칸: ust10y J1 글의 J3(답 pass, 다른 판정 2/2)",
        "- Claude 판정이 모두 답지와 다른 칸: 없음",
    ]


def claim_record(model, table):
    counts = {"count_in_range": True, "unknown_evidence": [], "direct_numbers": []}
    return {"call": {"task": "a", "table": table, "model": model}, "counts": counts}


def test_criterion_1_needs_both_tables():
    both = [claim_record("gpt-6-luna", "samsung"), claim_record("gpt-6-luna", "ust10y")]
    assert criterion_1(both)["gpt-6-luna"] is True
    assert criterion_1(both[:1])["gpt-6-luna"] is False
