# `tests/test_asset_catalog.py`

## 이 파일이 지키는 것

자산 목록 파일(`app/catalog/assets.toml`)이 틀리면 앱이 켜지지 않는다는 것, 목록에 없는 종목으로는 `assets` 행이 생기지 않는다는 것, 같은 종목을 동시에 만들어도 행이 하나라는 것, 그리고 목록 API와 가격 응답이 목록과 맞는다는 것. 코드 설명은 `docs/study/code/services-asset_catalog.md`에 있다.

## 테스트마다

| 테스트 | 막으려는 사고 | 확인하는 것 | 입력을 고른 이유 |
|---|---|---|---|
| `test_shipped_catalogue_loads_with_every_current_asset` (`:50`) | 옮기다가 자산이나 묶음을 빠뜨린다 | 실제 파일이 읽히고 21개, 묶음 5개가 순서대로 있다. 숨긴 것은 `XAU` 하나, 제공하는 것은 20개, 제공 묶음은 `commodities`를 뺀 넷 (PR 1-D) | 파일의 `[[assets]]` 개수와 모델의 개수를 둘 다 센다. 모델이 조용히 항목을 버리면 둘이 다르다 |
| `test_retired_and_hidden_tickers_are_not_found_by_ticker_or_label` (`:64`, PR 1-D) | 지운 13종이나 숨긴 금이 찾는 함수로 다시 잡힌다 | 13종과 `XAU`가 `get`, `find`로 `None`, 이름표 `Gold`도 `None`, 13종이 파일에 없다 | 지운 13종을 테스트 안에만 적었다. 앱 코드에는 지운 종목의 목록을 두지 않기로 했다 |
| `test_loader_rejects_inconsistent_catalogue` (`:83`, 다섯 경우) | 목록이 겹치거나 없는 묶음을 가리켜도 앱이 켜진다 | 종목 코드, 별명, 묶음, 첫 화면 순서가 틀리면 `ValidationError` | 별명은 `"Samsung"`과 `"samsung "`처럼 대소문자와 공백만 다른 경우를 따로 둔다. 챗봇이 소문자로 찾기 때문이다 |
| `test_loader_rejects_unknown_kind_and_unknown_field` (`:88`) | DB에 없는 종류를 적거나 칸 이름을 잘못 적는다 | `kind = "FX"`와 모르는 칸 `colour`를 거절한다 | `FX`는 가격 분류에는 있고 DB 종류에는 없다. 두 분류를 헷갈리는 실수를 그대로 흉내 냈다 |
| `test_row_is_created_only_for_a_catalogue_ticker_with_catalogue_name_and_kind` (`:112`) | 아무 종목이나 행이 된다. 이름과 종류가 호출한 곳마다 다르다 | `ZZZZ`는 `None`, 삼성전자는 목록의 이름표와 종류로 한 행 | 두 번 불러 같은 객체가 오는지도 본다 |
| `test_existing_row_is_returned_unchanged` (`:125`) | 이미 있는 행의 이름을 목록 값으로 덮어쓴다 | 먼저 넣은 `000660.KS` 행(`name = "old name"`)이 그대로다 | PR 1-D 전에는 `NVDA`를 썼다. `NVDA`는 이제 제공하지 않으므로 행을 돌려주지 않는다. 목록 이름표와 다른 이름을 넣어야 "고치지 않는다"가 보인다 |
| `test_no_row_is_created_for_a_retired_or_hidden_ticker` (`:141`, PR 1-D) | 지운 종목이나 숨긴 종목의 행이 새로 생긴다 | `NVDA`, `XAU`에 `None`이고 행이 0개 | 지운 것과 숨긴 것을 하나씩 |
| `test_creator_that_loses_the_race_reads_the_winners_row` (`:151`) | 두 요청이 동시에 만들 때 진 쪽이 500 오류를 낸다 | 진 쪽이 이긴 쪽의 행(`name = "winner"`)을 돌려준다 | SQLAlchemy가 `INSERT`를 보내기 직전에 다른 연결이 같은 종목을 먼저 넣게 한다(`before_cursor_execute`). 타이밍에 기대지 않고 매번 경쟁이 생긴다 |
| `test_concurrent_creators_on_postgres_leave_one_row_and_keep_their_other_writes` (`:178`, Postgres에서만) | 동시 생성에서 진 쪽이 같은 요청의 다른 변경까지 잃는다 | 8개가 동시에 만들어도 행은 하나이고, 각자 먼저 넣은 사용자 행 8개는 모두 남는다 | `asyncio.Barrier(8)`로 여덟이 모두 사용자 행을 쓴 뒤 한꺼번에 출발하게 했다. 이것이 없으면 차례로 끝나 경쟁이 생기지 않을 수 있다 |
| `test_comment_on_label_or_ticker_uses_one_catalogue_row_and_unknown_is_404` (`:217`) | 이름표로 댓글을 달면 500 오류(PR 1-B 전의 버그) | 종목 코드와 이름표가 같은 행을 쓰고, 없는 종목은 404 | 종목 코드로 먼저 단 뒤 이름표로 단다. 예전 코드가 실패하던 순서다 |
| `test_catalog_endpoint_returns_groups_and_listed_assets_without_login` (`:244`) | 목록 API가 빠지거나 로그인을 요구한다 | 제공 묶음의 순서, 제공 종목 전체, 삼성전자 항목 전체, 첫 화면 넷(`^KS11`, `^KQ11`, `KRW=X`, `KTB_10Y`) | 첫 화면 넷은 PR 1-D에서 사용자가 정한 순서다 |
| `test_catalog_endpoint_leaves_out_unlisted_assets` (`:266`) | `listed = false`가 무시된다 | 숨긴 자산이 응답에 없다 | 임시 목록을 `main.CATALOG`에 바꿔 끼운다 |
| `test_price_response_covers_exactly_the_catalogue` (`:277`) | 가격 수집이 목록의 일부만 돌거나 목록 밖 종목을 돈다 | 가격 캐시의 (묶음, 이름표, 종목 코드)가 제공 자산과 정확히 같다. 숨긴 금은 없다 (PR 1-D) | `MARKET_LIVE_TICKERS = "VERIFY_NONE"`으로 외부 호출 없이 데모 값만 쓴다 |

## 망가뜨려 본 결과

2026-12-22에 코드를 일부러 틀리게 고치고 이 파일을 돌렸다. 각 변경은 돌린 뒤 되돌렸다.

| 바꾼 것 | 실패한 테스트 |
|---|---|
| 별명 비교에서 `strip().lower()`를 뺐다 | `test_loader_rejects_inconsistent_catalogue[alias-case-and-space]` |
| 없는 묶음 검사를 뺐다 | `test_loader_rejects_inconsistent_catalogue[group]` |
| 목록 API에서 `listed` 거르기를 뺐다 | `test_catalog_endpoint_leaves_out_unlisted_assets` |
| 목록에 없는 종목도 행을 만들게 했다 | `test_row_is_created_only_for_a_catalogue_ticker_with_catalogue_name_and_kind` |
| 다시 읽기를 뺐다(읽고 없으면 넣기만) | SQLite 경쟁 테스트, Postgres 동시 테스트 둘 다 |
| SAVEPOINT를 빼고 `flush()` 뒤 `IntegrityError`만 잡았다 | SQLite 경쟁 테스트(`PendingRollbackError`), Postgres 동시 테스트(8번 돌려 8번 실패) |

Postgres 테스트는 처음에 출발선(`Barrier`)이 없었다. 그때는 SAVEPOINT를 뺀 코드가 통과하는 때가 있었다. 출발선을 넣은 뒤에는 SAVEPOINT를 뺀 코드가 8번 모두 실패했고, 원래 코드는 5번 모두 통과했다.

## 배운 것

- 동시성 테스트는 "동시에 출발한다"를 테스트가 직접 만들어야 한다. `asyncio.gather`만으로는 앞의 작업이 끝난 뒤 다음 작업이 시작될 수 있다.
- SQLite는 쓰는 연결이 하나뿐이다. 처음에 SQLite 경쟁 테스트에서 사용자 행을 먼저 쓰게 했더니 경쟁자가 `database is locked`로 실패했다. 그 경우는 Postgres 테스트로 옮겼다.

## 빈틈과 다음에 할 일

- Postgres 테스트는 `TEST_POSTGRES_URL`이 있을 때만 돈다. 로컬 `pytest`에서는 건너뛴다. CI의 `backend-postgres` 작업이 돌린다.
- `news_symbol without news` 검사와 `duplicate label` 검사는 테스트가 없다.
- 지운 자산이 API, 챗봇, 알림으로 새지 않는 것은 `test_retired_assets.py`가 지킨다(`docs/study/tests/test_retired_assets.md`).
- 리포트 쪽 호출(`ai_service.ensure_scheduled_report_assets`가 목록 밖 종목을 건너뛰는 것)은 이 파일이 아니라 기존 리포트 테스트가 간접으로 지킨다.
