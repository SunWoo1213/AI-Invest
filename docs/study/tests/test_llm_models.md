# `backend/tests/test_llm_models.py`

- 작성일: 2026-12-21
- 대상 코드: [`../code/core-llm_models.md`](../code/core-llm_models.md)

## 1. 이 파일이 지키는 것

통하지 않는 (모델, 추론 강도) 조합이 앱 시작에서 걸러지고, 통하는 조합과 꺼진 기능은 막지 않는다.

## 2. 테스트마다

| 테스트 | 왜 있나 | 입력을 이렇게 고른 이유 |
|---|---|---|
| `test_usable_combinations_have_no_problem` (5가지) | 지금 쓰는 조합과 바꿀 후보의 조합이 통과해야 한다 | 날짜가 붙은 이름, 두 계열(`gpt-4o`, `gpt-4.1`), 후보 둘 |
| `test_unusable_combinations_are_reported` (8가지) | 잘못된 조합을 하나씩 | 강도 생략(이름만 바꾼 경우), `medium`, 대문자 `"None"`, 비추론에 강도, `gpt-4o-transcribe`(접두사 함정), 대문자 모델 이름, 빈 이름 |
| `test_problem_names_the_settings_to_change` | 오류 문장만 보고 고칠 수 있어야 한다 | 챗봇 변수 이름을 넘겨, 이름이 문장에 들어가는지 본다 |
| `test_default_settings_are_accepted` | 아무것도 설정하지 않은 배포가 떠야 한다 | |
| `test_reasoning_model_without_effort_stops_startup_and_says_how_to_fix` | 이 작업의 핵심 사고(이름만 바꾸기)를 막는다 | |
| `test_reasoning_model_with_effort_none_is_accepted` | 올바르게 바꾼 경우는 통과 | |
| `test_blank_effort_means_not_set_and_spaces_are_trimmed` | `.env`에 값 없이 적거나 공백이 낀 경우 | |
| `test_settings_of_a_switched_off_feature_do_not_stop_startup` | 쓰지 않는 설정 때문에 사이트가 내려가면 안 된다 | 리포트와 챗봇 각각 |
| `test_chatbot_settings_are_checked_when_the_chatbot_llm_is_on` | 위 테스트의 반대쪽. 켜면 검사한다 | |

`Settings(_env_file=None, ...)`로 만든다. 저장소의 `.env`를 읽지 않게 하려는 것이다.

## 3. 망가뜨려 본 결과 (2026-12-21)

| 틀리게 고친 것 | 실패한 테스트 |
|---|---|
| 정확한 이름 대신 접두사로 맞춤 | `test_unusable_combinations_are_reported[gpt-4o-transcribe-None]` |
| 꺼진 기능도 검사 | `test_settings_of_a_switched_off_feature_do_not_stop_startup` |
| 설정 검증이 문제를 무시 | `test_reasoning_model_without_effort...`, `test_chatbot_settings_are_checked...` |
| 공백을 떼지 않음 | `test_blank_effort_means_not_set_and_spaces_are_trimmed` |
| hermetic 규칙 한 줄 삭제 | `test_verify_skill_contract.py::test_every_setting_has_a_rule_and_every_rule_has_a_setting` |

## 4. 배운 것

1. 독립 검토가 찾은 문제(접두사가 `gpt-4o-transcribe`를 통과시킴)를 그대로 테스트 입력으로 넣었다. 지적을 문서에만 적으면 다음 사람이 접두사로 되돌릴 수 있다.
2. "거부한다"는 테스트에는 "거부하지 않는다"는 짝이 필요하다. 짝이 없으면 무엇이든 거부하는 코드도 통과한다.
3. 초안은 `config.py`의 import 한 줄이 빠져 앱 전체가 뜨지 않았는데, 테스트를 쓰기 전이라 몰랐다. 코드를 쓰면 바로 돌린다.
