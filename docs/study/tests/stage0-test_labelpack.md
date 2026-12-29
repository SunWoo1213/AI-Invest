# experiments/stage0/tests/test_labelpack.py

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_labelpack.py -q`. 연습 모드(`--task c`)를 한 번 돌려 결과 폴더를 pytest의 임시 폴더에 만들고, 그 폴더로 테스트를 돈다(`scope="module"`이라 파일 안의 테스트가 한 번 만든 것을 함께 쓴다). 고침 계획 `docs/harness/records/project/stage0-materials-fix-plan-2026-12-29.md` 1단계에서 만들었다.

## 1. 이 파일이 지키는 것

꾸러미에 답이 들어가지 않는다, 꾸러미와 대응표는 저장소 밖에 따로 쓴다, 예전 꾸러미와 섞이지 않는다, 열두 벌이 다 있을 때만 쓴다.

## 2. 테스트마다

### `test_packet_has_twelve_shuffled_sets_and_a_separate_mapping`

꾸러미 폴더에 `set-01.md`~`set-12.md`만 있고, 대응표는 다른 폴더에 있으며 열두 번호가 서로 다른 열두 (사실표, 글)을 가리키는가. 대응표의 순서가 정렬된 순서와 다른가(씨앗 5로 섞인 것).

### `test_packet_holds_only_instructions_and_input`

- **왜**: 이 스크립트의 쓸모는 "답을 모르는 쪽이 매긴다"는 것 하나다. 답이 한 글자라도 새면 쓸모가 없다.
- **확인**:
  - 열두 벌의 글이 서로 다르다.
  - 지시문(`EDITOR_RULES`)이 한 번씩 들어 있다.
  - 입력 부분(`## 입력` 뒤)에 기준 이름 J1~J5, "clean", "criterion", "variant", "심은", "결함"이 없다.
  - 꾸러미 전체에 판정 값(`"pass"`, `"fail"`), `either`, `dry_run`(멈춘 이유), `answer`, `matches`(답지와 견준 결과), 그리고 `defects.json`의 `why` 글이 하나도 없다.
- **입력을 왜 그렇게 골랐나**: 기록 파일(`calls/*.json`)에 들어 있는 것 가운데 답을 드러내는 항목의 이름과 값을 모두 찾아본다. 지시문은 기준 J1~J5를 풀어 쓰므로 기준 이름은 입력 부분에서만 찾는다.

### `test_refuses_to_write_inside_the_repository`

꾸러미 폴더가 저장소 안일 때와 대응표가 저장소 안일 때, 각각 종료 코드 2, "저장소 안에는 쓰지 않는다", 저장소 안의 그 경로가 생기지 않았다, 다른 쪽 경로(임시 폴더)에도 아무것도 쓰지 않았다.

- **함정**: 저장소 안의 경로 이름에 매번 새로 만든 임의의 이름(`uuid.uuid4().hex`)을 넣는다. 처음에는 고정된 이름을 썼고, 다음에는 `tmp_path.name`을 썼다. `tmp_path.name`은 테스트 이름에서 만들어져 pytest를 따로 돌려도 같다. 변이를 여섯 개씩 함께 돌릴 때 "거절을 지운" 변이가 그 폴더를 만들면 다른 변이의 이 테스트까지 떨어져 결과가 흐려졌다. 실제로 변이 N33(요약에서 다시 볼 칸 줄을 뺌)이 이 섞인 실패 덕에만 "잡힌" 것으로 보였다.
- 거절이 깨진 코드에서는 이 테스트가 저장소 안(`experiments/stage0/runs/`)에 폴더를 남긴다. 그 폴더는 `.gitignore`가 막는 곳이 아니므로 `git status`에 보인다. 거절이 깨졌다는 신호로 남겨 둔다.

### `test_refuses_mapping_inside_the_packet`, `test_refuses_a_packet_folder_that_is_not_empty`, `test_refuses_a_run_without_all_twelve_editor_requests`

대응표가 꾸러미 폴더 안이면, 꾸러미 폴더에 예전 파일이 있으면(그 파일만 그대로 남는다), 결과 폴더에 일 C가 없으면(`--task a`로 돈 폴더) 종료 코드 2이고 꾸러미를 쓰지 않는다.

## 3. 망가뜨려 본 결과

2026-12-29 변이 다시 돌리기에서 `labelpack.py`에 넣은 변이 여섯 개는 모두 잡혔다.

| 고친 것 | 떨어진 테스트 |
|---|---|
| 저장소 안 거절을 지움 | `test_refuses_to_write_inside_the_repository` 둘 |
| 대응표가 꾸러미 안인지 보지 않음 | `test_refuses_mapping_inside_the_packet` |
| 꾸러미에 받은 답을 덧붙임 | `test_packet_holds_only_instructions_and_input` |
| 섞지 않음 | `test_packet_has_twelve_shuffled_sets_and_a_separate_mapping` |
| 비어 있지 않은 폴더를 받음 | `test_refuses_a_packet_folder_that_is_not_empty` |
| 열두 벌인지 보지 않음 | `test_refuses_a_run_without_all_twelve_editor_requests` |

처음 두 번 돌렸을 때는 위의 "함정" 때문에 다른 곳을 고친 변이 여덟 개(N26~N33)에서도 저장소 거절 테스트가 함께 떨어졌다. 임의의 이름으로 고친 뒤 세 번째로 돌려, 저장소 거절 테스트가 거절을 고친 두 변이(N24, N25)에서만 떨어지는 것을 확인했다.

## 4. 배운 것

- "새지 않는다"는 시험은 새면 안 되는 것의 목록을 기록의 실제 항목에서 뽑아야 한다. 머리로 떠올린 낱말 몇 개로는 빠진다.
- 테스트가 저장소 안에 무언가를 만들 수 있는 경로를 쓰면(거절이 깨졌을 때), 그 경로는 실행마다 달라야 하고 테스트가 끝나면 남지 않아야 한다.

## 5. 빈틈과 다음에 할 일

- 꾸러미를 나란히 놓고 견주면 멀쩡한 글과 바뀐 곳이 드러난다(`docs/study/code/stage0-labelpack.md` 6절). 이 테스트는 한 벌 안에 답이 없는 것만 본다.
- 실제 실행의 결과 폴더로는 시험하지 않는다. 요청은 연습 모드와 같다고 보고 있다(같은 `build_request`를 쓴다).
