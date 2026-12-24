# `backend/tests/test_asset_catalog_screen_fields.py`

## 이 파일이 지키는 것

PR 1-C에서 자산 목록에 더한 화면용 칸(`menu`, `title`, `display_name`, `snapshot`)과, 목록 API가 보이는 자산이 없는 묶음을 빼는 규칙. 프론트는 이 칸만 보고 메뉴, 묶음 제목, 이름, 스냅샷 카드를 그린다(`docs/study/code/store-catalogStore.md`). 프론트에는 테스트가 없으므로 "API가 화면에 필요한 값을 준다"를 여기서 지킨다.

기존 `test_asset_catalog.py`는 고치지 않고 새 파일에 두었다. 기존 테스트를 손대지 않고 그대로 통과시키는 것이 PR 1-C의 확인 조건이었다.

## 테스트마다

**`test_shipped_catalogue_serves_the_menu_titles_and_snapshot_cards_the_screens_show`**

- 왜 있나: `assets.toml`의 화면 문구가 PR 1-C 전에 프론트 코드에 적혀 있던 문구와 같아야 화면이 바뀌지 않는다. 누가 메뉴 이름이나 묶음 제목을 지우거나 바꾸면 여기서 걸린다.
- 확인하는 것: 제공 묶음 넷의 `(menu, title)`, 표시 이름이 다른 두 자산(`KRW=X` → `USD/KRW`, `DGS10` → `US 10Y Treasury Yield`), 숨긴 금(`XAU`)이 응답에 없음, 스냅샷 카드가 있는 네 자산(`^KS11`, `^KQ11`, `KRW=X`, `KTB_10Y`)과 그 묶음.
- PR 1-D에서 고친 것: 미국 주식 묶음을 지우고 원자재 묶음은 금을 숨겨 응답에서 빠졌다. 지운 S&P 500, 나스닥의 스냅샷 대신 KOSDAQ과 국고채 10년의 스냅샷을 더했다. 국고채 10년은 스냅샷이 없으면 스냅샷 화면이 금리를 `%` 없이 그렸다(검증 스킬로 확인).
- 입력: 저장소에 있는 목록 그대로. 값은 PR 1-C 전의 `Header.jsx`, `App.jsx`, `constants.js`, `MarketSnapshot.jsx`에서 옮겼다.

**`test_loader_rejects_a_snapshot_that_points_at_an_unknown_group`**

- 왜 있나: 스냅샷 카드는 `/category/<group>`으로 가는 링크다. 없는 묶음을 적으면 빈 화면으로 간다. 앱이 켜질 때 막는다.
- 확인하는 것: `group = "nowhere"`이면 `ValidationError`에 `unknown snapshot group`이 들어 있다.

**`test_loader_rejects_a_snapshot_with_a_missing_part`**

- 왜 있나: 카드의 세 값(묶음, 제목, 설명) 가운데 하나가 빠지면 화면에 빈칸이 생긴다.
- 확인하는 것: `description`이 없으면 `ValidationError`.

**`test_a_group_whose_assets_are_all_unlisted_leaves_the_response`**

- 왜 있나: 묶음의 자산을 모두 숨겼는데 메뉴에 그 묶음이 남으면, 눌렀을 때 빈 화면이다. 설계서 4절 PR 1-D의 확인 조건("화면에 미국 주식 메뉴가 없다")이 자료 한 줄로 되게 한다. PR 1-D에서 실제로 금을 숨기자 원자재 메뉴가 이 규칙으로 사라졌다.
- 확인하는 것: 묶음 둘(`kr`, `coin`) 가운데 `coin`의 유일한 자산이 `listed = false`이면 응답의 묶음은 `kr` 하나다. 그 묶음의 칸 다섯(`key`, `label`, `order`, `menu`, `title`)과, 적은 `display_name`이 응답에 오는 것도 함께 본다.
- 입력: `coin` 묶음에는 `menu`와 `title`을 적지 않았다. 둘 다 고를 수 있는 칸이라 없어도 읽혀야 한다.

## 망가뜨려 본 결과

2026-12-22에 코드를 일부러 틀리게 고쳐 이 파일만 돌렸다.

| 고친 곳 | 실패한 테스트 |
|---|---|
| `main.py`의 묶음 거르기(`if positions[group.key]`)를 `if True`로 | `test_a_group_whose_assets_are_all_unlisted_leaves_the_response` 하나 |
| `asset_catalog.py`의 `unknown snapshot group` 검사를 늘 빈 목록으로 | `test_loader_rejects_a_snapshot_that_points_at_an_unknown_group` 하나 |

둘 다 되돌린 뒤 전체가 통과했다(335 통과, 2 건너뜀).

## 배운 것

- 응답의 모양을 칸 단위로 못 박은 테스트가 있으면, 칸을 더하는 일이 그 테스트를 깬다. 이번에는 "적힌 자산에만 칸을 보낸다"로 피했다. 다음에 응답을 다시 설계할 때(단계 2)는 칸을 늘 보내고 테스트를 함께 고치는 편이 프론트를 단순하게 한다.

## 빈틈과 다음에 할 일

- 프론트가 이 칸을 제대로 읽는지는 여기서 보지 않는다. 그 확인은 검증 스킬의 스크린샷 비교에 기댄다.
- `display_name`이 비어 있는 문자열(`""`)이면 API가 그 칸을 보내지 않으므로(`main.py:398`) 화면에는 `label`이 보인다. 이 동작은 테스트하지 않는다.
