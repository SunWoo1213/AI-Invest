# `app/services/asset_catalog.py` 와 `app/catalog/assets.toml`

## 한 줄 요약

서비스가 아는 자산 21종과 묶음 5개를 한 파일에 적고(PR 1-D 기준, 그 가운데 제공하는 것은 20종), 백엔드가 그 파일만 읽게 한다. 이 모듈이 없으면 자산 하나를 숨기거나 더할 때 백엔드 파일 여섯 곳(`market_service.py`, `ai_service.py`, `chat_tools.py`, `community.py`, `main.py`, 그리고 각 파일 안의 사전 여러 개)을 같이 고쳐야 하고, 한 곳을 빠뜨려도 아무도 모른다.

## 생긴 계기

- 단계 1(토대) 설계서 3.1절: `docs/harness/records/project/stage1-foundation-design-2026-12-22.md:50-64`
- 같은 설계의 독립 검토 B1, B2: `docs/harness/records/project/evidence/stage1-2026-12-22/review.md:11-18`
- 사용자 결정: 자산 목록의 주인은 자료 파일로 한다. 화면에서 뺄 자산은 나중 PR(1-D)에서 지운다. 이 PR은 목록을 옮기기만 하고 동작은 바꾸지 않는다.
- PR 1-D: 미국 주식 10종, 미국 지수 2종, 은을 파일에서 지웠다. 금은 `listed = false`로 숨겼다. 두 경우의 DB 행은 남기고, 어느 길로도 닿지 않게 막았다(`docs/study/code/api-deps.md`).

PR 1-B 전에는 같은 목록이 여러 벌 있었다.

| 있던 곳 | 담던 것 |
|---|---|
| `market_service.py`의 `INDICES`, `US_TOP10`, `KR_TOP10`, `BONDS`, `KR_BONDS`, `COMMODITIES`, `FX`, `CRYPTOS`, `COMMODITIES_NEWS_SYMBOLS` | 가격·뉴스를 모을 종목, 영어 이름표, 가격 분류 |
| `ai_service.py`의 `SCHEDULED_REPORT_ASSET_CATALOG`, `get_asset_category` | 리포트 대상의 이름과 DB 종류 |
| `chat_tools.py`의 `CATEGORY_ROUTES`, `_kr_name`, `_bond_name`, `_commodity_name`, `_crypto_name`, 별명 목록 | 챗봇이 쓰는 한국어 이름과 별명 |
| `community.py`의 `_category_from_cache_group`, `_find_cached_asset_payload` | 댓글을 달 때 만들 `assets` 행의 종류. 가격 캐시를 뒤져서 정했다 |
| `main.py`의 채권 이력 분기 | 채권 종목 이름을 직접 적은 목록 |

## 구성 요소

### 1. 자료 파일 `assets.toml`

**무엇을 하나.** 묶음은 `[[groups]]`, 자산은 `[[assets]]`로 적는다. TOML에서 `[[이름]]`은 "이 이름의 목록에 항목 하나를 더한다"는 뜻이다. 파이썬으로 읽으면 이렇게 된다.

```python
{"groups": [{"key": "macro", "label": "주요 지수·환율", "keywords": [...]}, ...],
 "assets": [{"ticker": "^KS11", "label": "KOSPI", ...}, ...]}
```

자산 칸의 뜻:

| 칸 | 뜻 | 예 (삼성전자) |
|---|---|---|
| `ticker` | 종목 코드. 가격을 가져오고 DB 행을 찾는 열쇠 | `"005930.KS"` |
| `label` | 영어 이름표. `/api/market/prices` 응답의 열쇠이고 새 DB 행의 `name` | `"Samsung Electronics"` |
| `name` | 챗봇이 보여 주는 이름 | `"삼성전자"` |
| `kind` | DB의 `AssetCategory` 값 | `"STOCK_KR"` |
| `price_category` | 가격 수집기가 쓰는 분류. `FX`, `US_BOND`, `KR_BOND`처럼 DB 종류에 없는 값이 있다 | `"STOCK_KR"` |
| `group` | 속한 묶음의 `key` | `"kr_top10"` |
| `listed` | 서비스가 제공하는지. `false`면 지운 것과 똑같이 어디에도 나오지 않는다(PR 1-D). 지운 것과 다른 점은 파일에 남아 있어서 `true` 한 줄로 돌아온다는 것 | `true`. 금은 `false` |
| `home` | 첫 화면 카드 순서. 0이면 카드가 아니다 | (없음 → 0) |
| `news` | 뉴스를 모을지 | `true` |
| `news_symbol` | 뉴스를 다른 코드로 찾아야 할 때 | 금은 `"GC=F"` |
| `aliases` | 챗봇이 알아듣는 다른 이름 | `["삼성전자", "삼성", "005930"]` |
| `display_name` | 화면에 보일 이름. `label`과 다를 때만 적는다 (PR 1-C) | (없음 → `label`) |
| `snapshot` | 스냅샷 화면(`/market/<ticker>`)의 카드: 갈 묶음, 제목, 설명 (PR 1-C) | (없음). 국고채 10년은 `{ group = "bonds", title = "채권 대쉬보드", description = "..." }` |

묶음 칸: `key`(열쇠), `label`(챗봇이 쓰는 이름), `keywords`(챗봇이 묶음을 알아듣는 말), `menu`(위쪽 메뉴의 이름. 없으면 메뉴에 없다, PR 1-C), `title`(묶음 화면의 제목, PR 1-C). 이름이 이렇게 여러 벌인 것은 예전 화면의 문구를 그대로 지키기 때문이다(`KR TOP 10`, `한국 주식`, `한국 주식 TOP10`). 문구를 하나로 맞추는 일은 화면이 바뀌는 일이라 따로 정한다.

**왜 이렇게 썼나.**

- 순서 칸(`order`)을 두지 않았다. 파일에 적힌 순서가 곧 순서다. 순서 칸이 있으면 줄을 옮길 때 숫자도 고쳐야 하고, 둘이 어긋날 수 있다.
- `name`과 `label`을 나눴다. 지수는 챗봇 이름도 영어(`"KOSPI"`)이고 PR 1-C 당시의 미국 주식도 그랬어서(`"NVDA"`) 설계서의 `name_ko`라는 이름이 맞지 않았다.
- `price_category`를 `kind`와 따로 둔다. 원/달러 환율(`KRW=X`)은 가격 수집에서는 `FX`이고 DB에서는 `INDEX`다. 한 칸으로 합치면 둘 중 하나가 바뀐다.

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| DB의 `assets` 표를 주인으로 하고 열을 늘린다 | 목록을 바꿀 때마다 마이그레이션이 필요하다. 테스트와 검증 환경마다 행을 넣어야 한다. 배포 DB가 저장소와 달라져도 알 수 없다(설계서 3.1 나 안) |
| 앱이 켜질 때 파일 내용을 표에 맞춰 넣는다 | 검토자가 돌려 보니 두 가지가 깨졌다. 검증 스킬의 씨앗(`seed.py`)이 같은 종목을 다시 넣다가 `IntegrityError`로 실패했다(B1). 프로세스 여섯을 동시에 켜니 다섯이 `UniqueViolation`으로 실패했다(B2) |
| 사전 여러 개를 파이썬 목록 하나로 합친다 | 목록이 코드 안에 남는다. 사용자가 바란 것은 "숨길지 남길지를 자료로 바꾼다"이다 |

**함정.** `kind`에 `AssetCategory`에 없는 값(예: `"FX"`)을 쓰면 앱이 켜지지 않는다. DB에 새 종류를 더하려면 마이그레이션이 필요하므로, 이 파일만 고쳐서는 안 된다.

### 2. 검사하는 모델 `AssetCatalog` (`asset_catalog.py:21-100`)

**무엇을 하나.** 읽은 사전을 pydantic 모델로 바꾸면서 검사한다. 하나라도 틀리면 `ValueError`를 던지고, 이 모듈을 import하는 순간(`asset_catalog.py:108`) 앱 시작이 멈춘다.

검사하는 것:

1. 모르는 칸이 있으면 실패한다. `ConfigDict(extra="forbid")`가 하는 일이다(`:22`). 오타 난 칸(`colour`)이 조용히 무시되지 않는다.
2. `kind`는 `AssetCategory` 값, `price_category`는 `PriceCategory`에 적힌 여덟 값만 받는다(`:18`, `:43-44`). `Literal[...]`은 "이 문자열들 가운데 하나만"이라는 타입이다.
3. `_check`(`:64-84`)가 목록 전체를 본다. 종목 코드, 이름표, 별명, 묶음 열쇠, 첫 화면 순서가 겹치면 실패한다. 없는 묶음을 가리켜도 실패한다. 스냅샷 카드가 없는 묶음을 가리켜도 실패한다(PR 1-C). `news` 없이 `news_symbol`만 있어도 실패한다.
4. `snapshot`은 따로 된 모델(`CatalogSnapshot`, `:33-36`)이라서 `group`, `title`, `description` 가운데 하나라도 빠지면 실패한다.

**왜 이렇게 썼나.**

- `@model_validator(mode="after")`는 칸마다의 검사가 끝난 뒤 모델 전체를 받아 한 번 더 검사하는 자리다. "두 자산의 종목 코드가 겹친다"는 칸 하나만 봐서는 알 수 없으므로 이 자리가 필요하다.
- 문제를 하나 찾고 멈추지 않고 모두 모아 한 번에 던진다(`:80-82`). 파일을 고치는 사람이 한 번에 다 본다.
- 별명은 `strip().lower()`로 비교한다(`:71`). 챗봇은 질문을 소문자로 바꿔 찾으므로 `"Samsung"`과 `"samsung "`은 같은 별명이다. 한 자산 안의 같은 별명은 집합(`{...}`)으로 먼저 하나로 줄인다. 그래서 `"삼성전자"`가 `name`과 `aliases`에 둘 다 있어도 문제가 아니다.
- `frozen=True`(`:22`)는 읽은 뒤 값을 바꾸지 못하게 한다. 모든 모듈이 같은 `CATALOG` 객체를 나눠 쓰므로, 한 곳이 바꾸면 다른 곳도 바뀐다. 그것을 막는다.

입력과 출력의 예:

```text
같은 ticker 두 번  → ValueError: duplicate ticker: ['005930.KS']
kind = "FX"        → ValidationError: kind ... Input should be 'STOCK_US', 'STOCK_KR', ...
group = "nowhere"  → ValueError: unknown group: ['nowhere']
```

**찾는 함수.**

| 함수 | 하는 일 | 예 |
|---|---|---|
| `provided` (`:85-87`) | `listed = true`인 자산만. 아래 세 함수가 모두 이것을 본다(PR 1-D) | 21종 가운데 금을 뺀 20종 |
| `provided_groups()` (`:89-91`) | 제공 자산이 하나라도 있는 묶음만 | `commodities`가 빠진 넷 |
| `get(ticker)` (`:93`) | 제공 자산을 종목 코드로 찾는다 | `get("KRW=X").label == "USDKRW"`, `get("XAU") is None`, `get("NVDA") is None` |
| `find(key)` (`:96`) | 제공 자산을 종목 코드나 이름표로 찾는다. 댓글 주소에 이름표가 올 수 있어서 있다 | `find("Samsung Electronics").ticker == "005930.KS"`, `find("Gold") is None` |
| `in_group_order()` (`:99`) | 묶음 순서대로, 묶음 안에서는 파일 순서대로 | 챗봇 후보 목록과 `/api/market/catalog` |

숨긴 자산까지 보는 것은 `CATALOG.assets`(파일 그대로)뿐이고, 파일 검사와 테스트만 쓴다. `get`이 숨긴 자산을 보지 않게 한 이유는 `docs/study/code/api-deps.md` 3-1절.

**함정.** 목록이 21개라서 `get`과 `find`는 앞에서부터 훑는다. 수천 개가 되면 사전을 만들어 두는 편이 낫다.

### 3. 읽는 함수 `load_catalog` (`:103-105`)

`tomllib`은 파이썬 3.11부터 표준 라이브러리에 있는 TOML 읽기 모듈이다. 읽기만 하고 쓰지는 못한다. 파일을 바이너리 모드(`"rb"`)로 열어야 한다. TOML은 UTF-8로 정해져 있어서 `tomllib`이 직접 글자를 풀기 때문이다. 텍스트 모드로 열면 `TypeError`가 난다.

`AssetCatalog.model_validate(사전)`은 사전을 모델로 바꾸면서 위의 검사를 모두 돈다. 테스트는 이 함수에 임시 파일 경로를 넘겨서 틀린 목록을 검사한다.

### 4. 행을 만드는 함수 `get_or_create_asset` (`:116-131`)

**무엇을 하나.** 종목 코드를 받아 `assets` 표의 행을 돌려준다. 순서는 이렇다.

1. 제공하지 않는 종목(목록에 없거나 `listed = false`)이면 `None`을 돌려준다. 행을 만들지 않는다.
2. 행이 이미 있으면 그대로 돌려준다. 이름과 종류를 고치지 않는다.
3. 없으면 목록의 이름표와 종류로 새 행을 넣는다.
4. 넣다가 "같은 종목이 이미 있다"(`IntegrityError`)가 나면, 다른 요청이 먼저 넣은 것이다. 그 행을 다시 읽어 돌려준다.

```text
get_or_create_asset(db, "005930.KS") → Asset(ticker="005930.KS", name="Samsung Electronics", category=STOCK_KR)
get_or_create_asset(db, "ZZZZ")      → None
get_or_create_asset(db, "XAU")       → None   (숨김, PR 1-D)
```

**왜 이렇게 썼나.** PR 1-B 전에는 행을 만드는 곳이 세 군데였고 서로 달랐다. 리포트 쪽(`ai_service`)은 자기 사전에서 종류를 정했고, 댓글 쪽(`community`)은 가격 캐시를 뒤져서 정했다. 그래서 가격을 아직 못 모은 시점에는 댓글을 달 수 없었고, 같은 원/달러 환율이 리포트 쪽에서는 `STOCK_US`, 댓글 쪽에서는 `INDEX`가 됐다. 이제는 세 곳 모두 이 함수를 부른다.

**`begin_nested()`가 하는 일.** 이 부분이 가장 낯설다.

```python
try:
    async with db.begin_nested():
        db.add(asset)
except IntegrityError:
    return await _asset_row(db, ticker)
```

- `begin_nested()`는 DB의 SAVEPOINT를 연다. SAVEPOINT는 "트랜잭션 안의 작은 트랜잭션"이다. 그 안에서 실패하면 그 부분만 되돌리고, 바깥 트랜잭션은 살아 있다.
- `async with` 블록이 끝날 때 SQLAlchemy가 쌓인 변경을 DB에 보낸다(flush). 같은 종목이 이미 있으면 여기서 `IntegrityError`가 난다. `assets.ticker`에 겹침 금지(unique) 제약이 있기 때문이다(`models.py:94`).
- 오류가 나면 SAVEPOINT만 되돌아간다. 그래서 같은 요청이 앞서 넣은 다른 변경(예: 댓글 작성자의 다른 행)은 남고, 다시 읽기(`_asset_row`)도 할 수 있다.

SAVEPOINT 없이 `db.add` 뒤 `db.flush()`만 하고 `IntegrityError`를 잡으면 어떻게 되나? SQLite와 Postgres에서 모두 돌려 봤다. 다시 읽기가 `PendingRollbackError`로 실패한다. flush가 실패하면 SQLAlchemy의 세션은 트랜잭션 전체를 되돌려야 하는 상태로 바뀌고, `rollback()` 전에는 아무 문장도 받지 않는다. `rollback()`을 부르면 같은 요청의 다른 변경까지 사라진다. 그래서 SAVEPOINT로 실패를 작게 가둔다.

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| 읽고 없으면 넣는다(재시도 없이) | 두 요청이 동시에 "없다"를 보고 둘 다 넣으면 하나가 `IntegrityError`로 실패한다. 사용자에게는 500 오류다 |
| Postgres의 `INSERT ... ON CONFLICT DO NOTHING` | 같은 일을 한 문장으로 한다. 하지만 테스트는 SQLite에서 돌고, DB마다 문법이 다르다. 지금 방식은 두 DB에서 같은 코드로 돈다 |
| 앱이 켜질 때 모든 행을 미리 넣는다 | 위 1절의 B1, B2 |

**함정.**

- SQLite는 쓰는 연결을 한 번에 하나만 허락한다. 한 요청이 다른 행을 먼저 쓰고 있으면 경쟁자는 기다리다 `database is locked`로 실패한다. 그래서 "다른 변경을 쥔 채 여럿이 동시에 만든다"는 경우는 SQLite로 재현할 수 없고, Postgres 테스트가 맡는다. 운영 DB는 Postgres다.
- 이미 있는 행의 이름과 종류는 고치지 않는다. 예전에 다른 값으로 만들어진 행은 그대로 남는다. 리포트 대상만은 예전처럼 덮어쓴다(`ai_service.py:249-250`).

## 원/달러 환율(`KRW=X`)의 종류를 `INDEX`로 한 이유

예전에는 만든 곳에 따라 종류가 달랐다. 댓글로 만들면 `INDEX`, 리포트로 만들면 `STOCK_US`였다. 하나를 골라야 했다.

- 사용자가 실제로 만드는 길은 댓글이다. 리포트 대상 기본값(`config.py:137`)에는 `KRW=X`가 없다.
- 새 종류(`FX`)를 더하면 마이그레이션이 필요하다. 이 PR은 DB를 바꾸지 않는다.
- `Asset.category`를 읽는 코드는 없다.

그래서 `INDEX`로 했다. 리포트 대상에 `KRW=X`를 직접 넣은 경우에만 리포트의 분석 틀이 `STOCK_US`에서 `INDEX`로 바뀐다. 그 리포트 파이프라인은 단계 7에서 새로 만든다.

## 쓰는 곳

| 파일 | 쓰는 것 |
|---|---|
| `market_service.py:150-168` | `_price_groups`, `_news_groups`, `NEWS_SYMBOLS`. 예전 사전과 같은 모양을 제공 자산에서만 만든다 |
| `ai_service.py:241-254` | 리포트 대상 행. 제공하지 않는 종목(지금은 기본값의 `XAU`)은 경고를 남기고 건너뛴다 |
| `ai_service.py:735-737` | 리포트 만들기. 제공하지 않는 종목은 캐시나 DB를 읽기 전에 `ValueError` (PR 1-D에서 앞으로 옮김) |
| `ai_service.py:859` | 리포트를 저장할 행 |
| `community.py:16-41`, `:87` | 댓글의 입구 검사와 댓글을 달 행. 종목 코드, 행 번호, 이름표를 받는다 |
| `deps.py:116-120` | 종목을 받는 라우트의 입구 검사 `provided_asset` (PR 1-D) |
| `favorite_service.py`, `notification_service.py:734`, `chat_service.py:547-554` | 즐겨찾기, 요약 알림, 챗봇의 현재 화면 종목 (PR 1-D) |
| `chat_tools.py:25-28`, `:226-245` | 챗봇의 묶음 안내, 후보 목록, 별명, 가격 캐시 |
| `main.py:380-404` | `GET /api/market/catalog` |
| 프론트 `store/catalogStore.js` | 위 API를 한 번 받아 메뉴, 묶음 화면, 첫 화면 카드, 스냅샷, 상세, 즐겨찾기 검색에 쓴다. 설명은 `docs/study/code/store-catalogStore.md` |

`/api/market/catalog`의 응답 예:

```json
{"groups": [{"key": "macro", "label": "주요 지수·환율", "order": 1, "menu": null, "title": "주요 지표/환율"}, ...],
 "assets": [{"ticker": "^KS11", "name": "KOSPI", "label": "KOSPI", "group": "macro", "order": 1, "home": 1,
             "snapshot": {"group": "kr_top10", "title": "한국 주식 대쉬보드", "description": "..."}}, ...]}
```

`display_name`과 `snapshot`은 적힌 자산에만 온다. 모든 자산에 붙이면 응답 모양을 칸 여섯으로 못 박은 기존 테스트(`test_asset_catalog.py:253-260`)가 깨진다.

`listed = false`인 자산은 이 응답에서 빠지고, 보이는 자산이 하나도 없는 묶음도 빠진다(PR 1-C). PR 1-C까지는 이 응답에서만 빠졌고 가격 수집, 뉴스, 챗봇, 행 만들기는 여전히 그 자산을 썼다. PR 1-D에서 `get`/`find`/`in_group_order`가 제공 자산만 보게 바꿔, 그 길도 모두 막았다. 지금 금이 그렇다. 원자재 묶음은 금 하나뿐이라 메뉴에서도 빠진다.

## 목록 밖에 남은 종목 이름

아래는 일부러 남겼다. 목록의 사본이 아니라 다른 일을 하는 표다.

| 위치 | 남긴 이유 |
|---|---|
| `price_providers.py` | 종목마다 어느 외부 API로 가져올지 정하는 길. PR 1-D에서 미국 주식, FRED 지수, 은의 길을 지웠다. 금(`XAU`, `GC=F`)의 FMP 길은 단계 2에서 금이 돌아올 때 쓰려고 남겼다 |
| `config.py:108`, `demo_market_data.py:8` | 실제 가격을 가져올 종목(설정값). 둘이 같은지 `test_price_providers`가 확인한다. PR 1-D에서 첫 화면 카드가 바뀌어 `^KQ11`, `KTB_10Y`를 더했다 |
| `demo_market_data.py:11-23` | 데모 가격의 씨앗. 목록에 없는 `DGS1`, `DGS2MO`, `DGS30`도 있다. 단계 2에서 데모 자료를 걷어낸다 |
| `config.py:137`, `ai_service.py:30-38` | 옛 리포트 파이프라인의 설정과 그 별명. PR 1-D에서 설정의 `NVDA`를 뺐다. 단계 7에서 바뀐다 |
| `macro_service.py:18-26` | 채권 이력을 가져올 외부 코드. 목록에 없는 만기도 이력을 준다. `main.py`의 이력 분기가 이 표를 본다 |
| `chat_tools.py:184-188` | "채권"처럼 모호한 질문에 내놓는 대표 둘 |
| `chat_grounding.py:39-50`, `notification_service.py:245` | 통화 기호 추측. PR 1-D에서 미국 주식 묶음과 미국 지수 분기를 지웠다. 분류 이름(`stock_us`)은 남아 있다 |
| `external_api_service.py:15-18` | Coingecko의 코인 이름표 |

## 바뀐 역사

- PR 1-B (2026-12-22): 새로 만들었다. 같은 PR에서 위 "있던 곳"의 사전들을 지웠다.
- PR 1-C (2026-12-22): 화면이 쓰는 칸(`menu`, `title`, `display_name`, `snapshot`)을 더했다. 목록 API가 보이는 자산이 없는 묶음을 뺀다. 프론트의 사본을 지웠다.
- PR 1-D: 13종을 지우고 금을 숨겼다. `provided`, `provided_groups`를 더하고 찾는 함수가 제공 자산만 보게 했다. 첫 화면 카드를 KOSPI, KOSDAQ, 원/달러, 국고채 10년으로 바꾸고, KOSDAQ과 국고채 10년에 스냅샷 카드를 더했다(없으면 스냅샷 화면이 국고채 금리를 `%` 없이 그렸다).

## 알려진 한계

- `/api/market/news`의 묶음 순서가 하나 바뀌었다. 예전에는 `cryptos`가 `commodities`보다 앞이었고, 이제는 목록 순서를 따른다. 내용은 같다.
- 이름표로 댓글을 달면 예전에는 500 오류가 났다(종목 코드 행이 이미 있을 때 같은 종목을 또 넣으려 했다). 이제는 같은 행을 쓴다.
- 댓글로 만든 새 행의 `name`이 종목 코드에서 영어 이름표로 바뀌었다. `Asset.name`을 읽는 곳은 쓰이지 않는 코드(`notification_service.py:957`) 하나뿐이다.

## 고칠 때 볼 것

- 자산을 더할 때: `assets.toml`에 한 항목. `price_providers.py`에 가져올 길이 없으면 가격이 비어 있다. 테스트 `test_shipped_catalogue_loads_with_every_current_asset`의 개수(21)를 고친다.
- 자산을 뺄 때: 파일에서 지운다. DB 행은 남아도 어느 길로도 닿지 않는다. `test_retired_assets.py`의 `NOT_PROVIDED`에 한 경우를 더하면 그 종목으로 모든 길을 다시 확인한다.
- 칸을 더할 때: `CatalogAsset`에 칸을 먼저 더한다. 안 그러면 `extra="forbid"`가 시작을 막는다.
- `begin_nested()`를 지우지 않는다. 지우면 Postgres 동시 생성 테스트가 실패한다(돌려 봄).
- `kind`의 값을 바꾸면 이미 있는 행은 바뀌지 않는다. 바꿔야 하면 마이그레이션을 따로 쓴다.

## 검수할 때 볼 것

- 같은 목록이 코드 안에 또 생기지 않았나? 종목 코드를 문자열로 적은 새 코드가 있으면 목록에서 가져올 수 있는지 묻는다.
- 새로 행을 만드는 곳이 `get_or_create_asset`을 거치나? `Asset(...)`을 직접 만드는 코드가 생기면 목록 밖 종목이 들어올 수 있다.
- 목록을 바꾼 PR이면 `/api/market/prices`의 응답이 어떻게 바뀌는지 적었나?

## 스스로 답해 볼 질문

1. `kind`와 `price_category`를 한 칸으로 합치면 어떤 자산의 무엇이 바뀌나?
2. `_check`에서 별명을 `lower()` 없이 비교하면 어떤 목록이 통과해 버리나? 챗봇에서는 무슨 일이 생기나?
3. SAVEPOINT 없이 `IntegrityError`만 잡으면 다시 읽기가 실패한다. 실패 뒤 `db.rollback()`을 부르고 다시 읽으면 무엇을 잃나?
4. 앱이 켜질 때 모든 행을 넣는 방식이 왜 검증 스킬의 씨앗과 부딪치나?
5. `listed = false`로 바꾼 자산의 가격은 여전히 모이나? PR 1-C와 1-D에서 답이 왜 달라졌나?

## 읽는 순서

1. `backend/app/catalog/assets.toml:1-49`: 묶음 다섯과 첫 자산 하나
2. `backend/app/services/asset_catalog.py:21-100`: 모델, 검사, 찾는 함수
3. `backend/app/services/asset_catalog.py:103-108`: 읽기
4. `backend/app/services/asset_catalog.py:116-131`: 행 만들기
5. `backend/app/services/market_service.py:150-168`: 예전 사전 모양을 다시 만드는 곳
6. `backend/app/api/community.py:16-41`, `:87`, `backend/app/services/ai_service.py:241-254`: 행 만들기를 부르는 곳
7. `backend/app/main.py:380-404`: 목록 API
8. `backend/app/api/deps.py:116-120`: 제공 자산만 통과시키는 입구 검사 (`docs/study/code/api-deps.md`)
9. `backend/tests/test_asset_catalog.py`: 테스트. 설명은 `docs/study/tests/test_asset_catalog.md`
