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

### `test_particle_does_not_eat_following_word_after_a_vowel_ending` (75–77줄)

- **왜**: 위의 `test_particle_does_not_eat_following_word`는 `{F1}`(값이 "원"으로 끝남, 받침 있음)을 쓴다. 받침이 있으면 "이"를 조사로 먹어도 다시 "이"를 붙이므로 결과가 같다. 그래서 `(?![가-힣])`를 지워도 그 테스트는 지났다(고침 계획 2.6의 25번).
- **입력**: `{F7}`은 "4.32%"로 그려지고 "퍼센트"로 읽혀 받침이 없다. "이번"의 "이"를 먹으면 "가"로 바꿔 "4.32%가번에도"가 된다. 그래서 차이가 드러난다. "로부터"도 함께 본다.

### `test_claim_direction_labels` (80–89줄)

주장 표에서 `caution`은 "조심할 이유", `positive`는 "좋게 볼 이유"로 보이는가. 둘을 바꿔 적어도 다른 테스트는 지났다(27번).

### `test_expert_headings` (92–100줄)

전문가 글에서 `numbers` 칸의 제목이 "수준과 변화", `announcements`가 "같은 날의 발표"이고, 제목이 그 칸의 문장보다 앞에 오는가. 쉬운 글의 제목만 보던 첫 묶음은 전문가 제목을 서로 바꿔도 지났다(28번).

## 3. 망가뜨려 본 결과

2026-12-29, 폴더를 임시로 복사해 한 군데씩 틀리게 고치고 전체 테스트를 돌렸다.

| 고친 것 | 떨어진 테스트(이 파일) |
|---|---|
| ㄹ 받침 규칙을 지움(`code in (0, RIEUL)` → `code == 0`) | `test_particle_after_rieul_takes_ro` |
| 변화 값의 부호를 남김(`abs` 지움) | `test_fill_puts_value_and_matching_particle`, `test_price_change_is_drawn_without_sign` |
| 전문가 글에서 bp 대신 %p | `test_fill_puts_value_and_matching_particle` |
| 시험용 표시 줄을 지움 | `test_text_starts_with_banner_and_keeps_section_order` |
| 25 조사 정규식에서 `(?![가-힣])`를 지움 | `test_particle_does_not_eat_following_word_after_a_vowel_ending` (고침 계획 1단계에서 더함) |
| 27 `CLAIM_LABELS`의 caution과 positive를 바꿈 | `test_claim_direction_labels` (같음) |
| 28 전문가 글의 `HEADINGS` 둘을 바꿈 | `test_expert_headings` (같음) |

뒤의 세 줄은 2026-12-29 고침 계획 1단계에서 같은 변이를 새 코드에 다시 적용해 확인했다. 첫 묶음에서는 셋 모두 살아남았다.

## 4. 배운 것

- 조사는 받침 하나로 정해지지 않는다. "으로/로"만 ㄹ 받침에서 예외다.
- 정규식으로 "뒤에 오는 글자"를 잡을 때는 그것이 정말 조사인지, 다음 낱말의 첫 글자인지 가려야 한다.
- 테스트의 입력이 틀린 코드에서도 같은 결과를 내면 그 테스트는 아무것도 지키지 않는다. 받침이 있는 값으로는 "조사를 먹었다가 다시 붙이는" 잘못이 보이지 않는다.

## 5. 빈틈과 다음에 할 일

- 날짜 범위가 달을 넘는 경우, 제목의 끝 글자가 한글이 아닌 경우는 시험하지 않는다. 지금 자료에는 없다.
