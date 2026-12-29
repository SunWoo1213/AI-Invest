import json
import uuid

import pytest

import labelpack
import run
from prompts import EDITOR_RULES
from tables import load_tables


@pytest.fixture(scope="module")
def dry_run(tmp_path_factory):
    out = tmp_path_factory.mktemp("runs")
    assert run.main(["--dry-run", "--task", "c", "--out", str(out), "--seed", "1"]) == 0
    [folder] = list(out.iterdir())
    return folder


def test_packet_has_twelve_shuffled_sets_and_a_separate_mapping(dry_run, tmp_path):
    packet, mapping = tmp_path / "packet", tmp_path / "secret" / "mapping.json"
    assert labelpack.main([str(dry_run), str(packet), str(mapping), "--seed", "5"]) == 0
    names = sorted(path.name for path in packet.iterdir())
    assert names == [f"set-{n:02d}.md" for n in range(1, 13)]
    sets = json.loads(mapping.read_text(encoding="utf-8"))["sets"]
    assert sorted(sets) == names
    shown = [(s["table"], s["variant"]) for s in sets.values()]
    assert len(set(shown)) == 12
    assert shown != sorted(shown)


def test_packet_holds_only_instructions_and_input(dry_run, tmp_path):
    packet = tmp_path / "packet"
    assert labelpack.main([str(dry_run), str(packet), str(tmp_path / "mapping.json")]) == 0
    defect_notes = [d["why"] for table in load_tables().values() for d in table.defects]
    bodies = {path.read_text(encoding="utf-8") for path in packet.iterdir()}
    assert len(bodies) == 12
    for body in bodies:
        assert body.count(EDITOR_RULES) == 1
        user_input = body.split("## 입력\n\n", 1)[1]
        for marker in ("J1", "J2", "J3", "J4", "J5", "clean", "criterion", "variant", "심은", "결함"):
            assert marker not in user_input
        for leak in ('"pass"', '"fail"', "either", "dry_run", "answer", "matches", *defect_notes):
            assert leak not in body


@pytest.mark.parametrize("where", ["packet", "mapping"])
def test_refuses_to_write_inside_the_repository(dry_run, tmp_path, where, capsys):
    inside = labelpack.REPO / "experiments" / "stage0" / "runs" / f"labelpack-{uuid.uuid4().hex}"
    packet, mapping = tmp_path / "packet", tmp_path / "mapping.json"
    if where == "packet":
        packet = inside
    else:
        mapping = inside / "mapping.json"
    assert labelpack.main([str(dry_run), str(packet), str(mapping)]) == 2
    assert "저장소 안에는 쓰지 않는다" in capsys.readouterr().out
    assert not inside.exists()
    assert not (tmp_path / "packet").exists()


def test_refuses_mapping_inside_the_packet(dry_run, tmp_path):
    packet = tmp_path / "packet"
    assert labelpack.main([str(dry_run), str(packet), str(packet / "mapping.json")]) == 2
    assert not packet.exists()


def test_refuses_a_packet_folder_that_is_not_empty(dry_run, tmp_path):
    packet = tmp_path / "packet"
    packet.mkdir()
    (packet / "old.md").write_text("예전 꾸러미", encoding="utf-8")
    assert labelpack.main([str(dry_run), str(packet), str(tmp_path / "mapping.json")]) == 2
    assert [p.name for p in packet.iterdir()] == ["old.md"]


def test_refuses_a_run_without_all_twelve_editor_requests(tmp_path):
    out = tmp_path / "runs"
    assert run.main(["--dry-run", "--task", "a", "--out", str(out)]) == 0
    [folder] = list(out.iterdir())
    assert labelpack.main([str(folder), str(tmp_path / "packet"), str(tmp_path / "mapping.json")]) == 2
    assert not (tmp_path / "packet").exists()
