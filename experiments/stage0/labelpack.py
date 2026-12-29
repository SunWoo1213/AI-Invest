import argparse
import json
import random
import sys
from pathlib import Path

from tables import TABLE_NAMES, VARIANT_NAMES

REPO = Path(__file__).resolve().parents[2]


def inside(path: Path, folder: Path) -> bool:
    return path.resolve().is_relative_to(folder.resolve())


def editor_requests(run_folder: Path) -> dict[tuple[str, str], tuple[str, str]]:
    found: dict[tuple[str, str], tuple[str, str]] = {}
    for path in sorted((run_folder / "calls").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        call = record["call"]
        if call["task"] != "c":
            continue
        request = (record["request"]["instructions"], record["request"]["input"])
        if found.setdefault((call["table"], call["variant"]), request) != request:
            raise ValueError(f"{call['table']} {call['variant']}의 요청이 호출마다 다르다")
    return found


def packet_text(number: int, instructions: str, user_input: str) -> str:
    return f"# 묶음 {number:02d}\n\n## 지시문\n\n{instructions}\n\n## 입력\n\n{user_input}"


def parse_args(argv):
    parser = argparse.ArgumentParser(description="편집장이 받는 입력 12벌을 답 없이 섞어 저장소 밖에 쓴다")
    parser.add_argument("run", type=Path, help="연습 모드의 결과 폴더(calls/가 있는 곳)")
    parser.add_argument("packet", type=Path, help="set-01.md~set-12.md를 쓸 빈 폴더. 저장소 밖이어야 한다")
    parser.add_argument("mapping", type=Path, help="번호와 글의 대응표를 쓸 파일. 저장소 밖, 꾸러미 폴더 밖이어야 한다")
    parser.add_argument("--seed", type=int, help="섞는 씨앗")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    for target in (args.packet, args.mapping):
        if inside(target, REPO):
            print(f"저장소 안에는 쓰지 않는다: {target}")
            return 2
    if inside(args.mapping, args.packet):
        print("대응표를 꾸러미 폴더 안에 두지 않는다. 매기는 쪽이 답을 보게 된다.")
        return 2
    if args.packet.exists() and any(args.packet.iterdir()):
        print(f"꾸러미 폴더가 비어 있지 않다: {args.packet}")
        return 2
    try:
        requests = editor_requests(args.run)
    except ValueError as error:
        print(error)
        return 2
    expected = {(table, variant) for table in TABLE_NAMES for variant in VARIANT_NAMES}
    if set(requests) != expected or len(set(requests.values())) != len(expected):
        print(f"일 C의 서로 다른 요청이 {len(expected)}벌이 아니다(찾은 것 {len(set(requests.values()))}벌).")
        return 2

    order = sorted(requests)
    random.Random(args.seed).shuffle(order)
    args.packet.mkdir(parents=True, exist_ok=True)
    sets = {}
    for number, key in enumerate(order, start=1):
        name = f"set-{number:02d}.md"
        (args.packet / name).write_text(packet_text(number, *requests[key]), encoding="utf-8")
        sets[name] = {"table": key[0], "variant": key[1]}
    args.mapping.parent.mkdir(parents=True, exist_ok=True)
    args.mapping.write_text(json.dumps({"run": str(args.run), "seed": args.seed, "sets": sets},
                                       ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"꾸러미 {len(sets)}벌: {args.packet}")
    print(f"대응표: {args.mapping}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
