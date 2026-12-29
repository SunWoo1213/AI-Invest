# experiments/stage0/tests/test_render.py

파일 이름 앞의 `stage0-`는 백엔드의 테스트 문서와 이름이 겹치지 않게 붙였다.

돌리는 법: `cd experiments/stage0 && python -m pytest tests/test_render.py -q` (이 폴더의 `requirements.txt`를 깐 환경). CI에서는 돌지 않는다(설계 3.8).

## 1. 이 파일이 지키는 것

모델이 쓴 `{F3}` 같은 번호가 읽는 사람에게 바른 값과 바른 조사로 보이는 것. 값이 틀리게 그려지면 모델이 아니라 코드가 거짓을 쓰게 된다.

## 2. 테스트마다

### `test_fill_puts_value_and_matching_particle` (19–36줄)

- **왜**: 조사 고르기의 경우가 많아서 한 함수로 표를 돈다. `@pytest.mark.parametrize`는 같은 테스트를 표의 줄마다 한 번씩 돌린다.
- **입력을 고른 까닭**: 받침 있음(원, 정), 받침 없음(트, 피, 표), ㄹ 받침(일), 두 글자 조사(이었/였, 이라), 사실표에 없는 번호(`{F99}`는 그대로 남아야 한다), 부호가 있는 값, %p의 두 수준.

### `test_particle_after_rieul_takes_ro` (39–41줄)

"9일로"처럼 ㄹ 받침 뒤에는 "으로"가 아니라 "로"다. 받침 유무만 보는 규칙으로는 틀린다.

### `test_particle_does_not_eat_following_word` (44–45줄)

`{F1}이번`의 "이"는 조사가 아니다. 정규식의 `(?![가-힣])`가 지킨다.

### `test_price_change_is_drawn_without_sign` (48–49줄)

-3.62는 "3.62%"로 그린다. 방향은 낱말이 맡는다(설계 3.3).

### `test_text_starts_with_banner_and_keeps_section_order` (52–62줄)

첫 줄이 시험용 표시인가, 모델이 칸을 거꾸로 줘도 정해진 순서로 그리는가, 주장 번호는 `show_claims=True`일 때만 붙는가.

### `test_glossary_prefers_longest_term`, `test_glossary_matches_alias` (65–72줄)

"52주 최고가보다"에서 "52주 최고가"가 통째로 찾아지는가, "5bp"에서 "베이시스포인트"가 찾아지는가.

## 3. 망가뜨려 본 결과

2026-12-29, 폴더를 임시로 복사해 한 군데씩 틀리게 고치고 전체 테스트를 돌렸다.

| 고친 것 | 떨어진 테스트(이 파일) |
|---|---|
| ㄹ 받침 규칙을 지움(`code in (0, RIEUL)` → `code == 0`) | `test_particle_after_rieul_takes_ro` |
| 변화 값의 부호를 남김(`abs` 지움) | `test_fill_puts_value_and_matching_particle`, `test_price_change_is_drawn_without_sign` |
| 전문가 글에서 bp 대신 %p | `test_fill_puts_value_and_matching_particle` |
| 시험용 표시 줄을 지움 | `test_text_starts_with_banner_and_keeps_section_order` |

## 4. 배운 것

- 조사는 받침 하나로 정해지지 않는다. "으로/로"만 ㄹ 받침에서 예외다.
- 정규식으로 "뒤에 오는 글자"를 잡을 때는 그것이 정말 조사인지, 다음 낱말의 첫 글자인지 가려야 한다.

## 5. 빈틈과 다음에 할 일

- 날짜 범위가 달을 넘는 경우, 제목의 끝 글자가 한글이 아닌 경우는 시험하지 않는다. 지금 자료에는 없다.
