# `backend/tests/test_retired_assets.py`

## 1. 이 파일이 지키는 것

서비스가 제공하지 않는 자산, 곧 목록 파일에서 **지운** 자산(`NVDA`, `^GSPC`, `XAG`)과 **숨긴** 자산(`XAU`, `listed = false`)은 DB에 행이 남아 있어도 어느 길로도 보이거나 쓰이지 않는다. 그리고 그 행은 지워지지 않는다. 설계서 3.2절의 표(`docs/harness/records/project/stage1-foundation-design-2026-12-22.md:104-111`)가 줄마다 여기서 테스트가 된다. 코드 설명은 `docs/study/code/api-deps.md`.

## 2. 준비물

### `seed_rows` (`:37-49`)

자산 행 하나에 저장된 리포트, 댓글, 즐겨찾기를 하나씩 넣는다. **실제 운영 DB에 남아 있을 모양 그대로**다. 리포트 본문은 `REPORT_BODY`(`:27`)라는 눈에 띄는 문장이라서, 어느 응답에든 섞여 나오면 문자열 검색으로 바로 잡힌다.

### `client_on_seeded_db` (`:60-95`)

- `create_test_sessionmaker()`: 메모리 안의 SQLite DB. 테스트가 끝나면 사라진다.
- `app.dependency_overrides`: FastAPI가 라우트에 넣어 주는 값(DB 세션, 로그인한 사용자)을 테스트용으로 바꿔 끼운다. 그래서 진짜 JWT 없이 로그인한 사용자로 부를 수 있다.
- `monkeypatch.setattr(deps, "get_user_entitlements", paid)`: 구독 확인이 언제나 PRO를 돌려주게 한다. 리포트 API가 구독 때문에 403을 내면 "목록 검사 때문에 404"인지 알 수 없기 때문이다.
- `MARKET_LIVE_TICKERS = "NONE_LIVE"`: 모든 종목이 데모 값을 쓴다. 외부 호출이 없다.
- `@pytest_asyncio.fixture`: `async def` 준비물은 이것으로 붙인다. 그냥 `@pytest.fixture`로 붙였더니 오류가 났다(작업 중 확인).

## 3. 테스트마다

### `test_an_asset_that_is_not_provided_is_unreachable_through_every_route_and_its_rows_stay` (`:98-160`)

**왜 있나.** 행이 남아 있으면 그 행을 거쳐 옛 리포트, 옛 댓글, 지어낸 소식이 다시 나온다. 독립 검토가 실제로 확인한 사고다.

**무엇을 확인하나.**

1. 종목을 받는 길 열 개가 모두 404이고 응답에 리포트 본문이 없다: 리포트, 최신 소식, 지난 값, 댓글 읽기(종목 코드와 행 번호 둘 다), 고치기, 지우기, 쓰기, 좋아요, 신고.
2. 즐겨찾기: 더하기는 400. 목록에는 남아 있되 `provided: false`. 로그인 전 즐겨찾기 가져오기는 그 종목을 건너뛰고 삼성전자만 더한다. 지우기는 된다(204).
3. 챗봇: 그 종목의 상세 화면에서 묻거나(`current_path`) 종목 이름을 넣어 물어도, 리포트 본문, `/detail/<종목>` 링크, 그 종목의 데모 소식이 답에 없다. 리포트, 시장 요약, 댓글, 즐겨찾기, 현재 화면 설명 다섯 갈래를 다 지난다.
4. 가격과 뉴스를 다시 모은 뒤(`update_prices_task`, `update_news_task`) 가격, 뉴스, 목록 API에 그 종목이 없다.
5. 마지막에 리포트와 댓글 개수가 처음과 같다. 막는 일이 지우는 일로 번지지 않았다.

**입력을 왜 그렇게 골랐나.** 네 종목이 각각 다른 길을 건드린다. `NVDA`는 미국 주식 공급자 경로, `^GSPC`는 주소에 `^`가 들어가서 `%5E`로 보내야 하는 경우, `XAG`는 원자재, `XAU`는 숨김(파일에는 있음)이다. `pytest.param(..., id=...)`로 이름을 붙여서 실패하면 `[hidden-XAU]`처럼 어느 경우인지 바로 보인다.

### `test_a_provided_asset_still_reaches_its_report_comments_and_context` (`:163-185`)

막는 검사가 너무 넓어서 제공 자산까지 막지 않는지 본다. 삼성전자로 리포트, 댓글 쓰기와 읽기, 최신 소식이 200이다. 위 테스트만 있으면 "모든 것을 404로 만드는" 잘못된 수정도 통과한다.

### `test_latest_context_accepts_a_bond_ticker_with_an_underscore` (`:188-196`)

`KTB_10Y`의 최신 소식이 200이다. 전에는 주소 정규식이 밑줄을 받지 않아 422였다. 목록 검사가 정규식을 대신하게 되면서 고쳐졌고, 다시 돌아가지 않게 막는다.

### `test_a_provided_asset_with_no_comments_yet_returns_an_empty_list` (`:198-205`)

행이 아직 없는 제공 자산의 댓글 목록은 `[]`이다. 댓글 읽기가 더는 행을 만들지 않게 바꿨기 때문에, 행이 없을 때 404가 나지 않는지 본다.

### `test_digest_neither_counts_nor_lists_an_asset_that_is_not_provided` (`:208-247`)

**왜 있나.** 즐겨찾기 요약 메일은 사용자의 즐겨찾기를 모두 적는다. 지운 종목을 그대로 두면 "NVIDIA: 확인 중"이 매일 나간다. "확인 중"은 "값이 아직 안 왔다"는 뜻이라 사용자를 속인다.

**무엇을 확인하나.** 즐겨찾기 넷(삼성전자, SK하이닉스, NVDA, XAU) 가운데 요약에 들어간 것은 둘이고(`asset_count` 2), 값이 없는 SK하이닉스는 그대로 `확인 중`이며, NVDA와 XAU는 어디에도 없다.

### `test_digest_is_not_sent_when_every_favourite_is_no_longer_provided` (`:250-267`)

즐겨찾기가 모두 지운 종목이면 빈 요약을 보내지 않는다.

### `test_report_generation_stops_before_reading_anything_for_an_asset_that_is_not_provided` (`:275-300`)

리포트 만들기 함수가 제공하지 않는 종목이면 DB도 캐시도 읽기 전에 `ValueError`로 멈춘다. DB 자리에 아무 메서드도 없는 객체를 넣어서, 읽으려 하면 `AttributeError`가 나게 했다. 수정 전에는 목록 검사가 DB를 읽은 뒤에 있어서 바로 그 `AttributeError`로 실패했다.

## 4. 수정 전에 돌린 결과

코드를 고치기 전에 이 파일을 먼저 쓰고 돌렸다. 그때 있던 9개 가운데 8개가 실패하고 1개(빈 댓글 목록)가 통과했다. 기록: 작업 중 임시 폴더의 `red-before-fix.txt`(커밋하지 않음). 리포트 만들기 테스트 둘은 그 뒤에 더했고, 더한 직후 `AttributeError`로 실패하는 것을 확인한 뒤 고쳤다. 고친 뒤 전체 `pytest -q`는 352 passed, 2 skipped다.

## 5. 망가뜨려 볼 곳

| 이렇게 고치면 | 실패할 테스트 |
|---|---|
| `asset_catalog.py:94`의 `self.provided`를 `self.assets`로 | 첫 테스트의 `hidden-XAU`, 요약 알림 테스트 |
| `main.py`의 리포트 API에서 `_asset=Depends(provided_asset)`를 지운다 | 첫 테스트 넷 모두(리포트 404 확인) |
| `community.py`의 `_get_comment_or_404`에서 `CATALOG.get` 조건을 지운다 | 첫 테스트(좋아요, 신고) |
| `chat_service.py`의 `_context_ticker`에서 `CATALOG.get` 확인을 지운다 | 첫 테스트의 챗봇 부분 |

위 표는 코드를 읽고 예상한 것이다. 실제로 하나씩 망가뜨려 돌려 보지는 않았다.

## 6. 배운 것

- "행을 남긴다"와 "보이지 않는다"는 따로 지켜야 한다. 행을 남기는 결정만으로는 아무 길도 막히지 않는다.
- 주소에 종목이 없는 길(댓글 번호, 챗봇의 현재 화면, 알림, 스케줄러)이 빠지기 쉽다. 그래서 테스트도 주소 목록만이 아니라 그 길들을 따로 지난다.

## 7. 빈틈과 다음에 할 일

- 종목을 받는 새 라우트가 생겨도 이 파일은 저절로 알지 못한다. 라우트 목록을 읽어 `{ticker}`가 들어간 주소를 모두 부르는 테스트로 바꾸면 빈틈이 줄어든다.
- 화면(상세의 "제공하지 않는 자산입니다", 마이페이지의 "제공 종료")은 이 파일이 아니라 검증 스킬의 `features/not-provided.md`로 확인한다.
