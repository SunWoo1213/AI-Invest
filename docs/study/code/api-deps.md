# `backend/app/api/deps.py`: 제공하는 자산인지 확인하는 입구 검사 (PR 1-D)

이 문서는 `deps.py` 가운데 PR 1-D에서 더한 부분, 곧 **"이 종목을 지금 서비스가 제공하는가"를 확인하는 함수 하나**와 그 함수를 부르는 곳을 설명한다. 같은 파일의 로그인 확인(`get_current_user`)과 구독 확인(`require_report_access`)은 아직 다루지 않는다.

## 1. 한 줄 요약

목록 파일(`backend/app/catalog/assets.toml`)에서 지운 종목(예: `NVDA`)과 숨긴 종목(예: `XAU`)의 DB 행은 그대로 남아 있다. 이 검사가 없으면 그 행을 통해 리포트, 댓글, 지어낸 소식, 챗봇 요약이 계속 나온다. 이 검사가 그 길을 모두 404로 닫는다.

## 2. 생긴 계기

- 사용자가 서비스를 한국 중심으로 바꾸면서 미국 주식 10종, 미국 지수 2종, 은을 빼기로 했다. 금은 단계 2까지 숨긴다.
- DB 행은 지우지 않기로 했다. 지우면 되돌릴 수 없고, 댓글과 저장된 리포트가 같이 지워진다(설계서 `docs/harness/records/project/stage1-foundation-design-2026-12-22.md:92-114`, 사용자 결정 6절 2번).
- 독립 검토가 실제로 돌려 확인했다. 행이 남아 있으면 `/api/reports/NVDA`가 저장된 리포트를 주고, 뺀 종목에 새 댓글이 달리고, `/api/market/latest-context/TSLA`가 200을 준다(같은 설계서 `:228`). 그래서 "종목을 받는 모든 입구에 목록에 있는가를 확인한다"로 정했다.

## 3. 구성 요소

### 3-1. 판단의 기준: `CATALOG.get` 과 `CATALOG.find` (`backend/app/services/asset_catalog.py:85-97`)

**무엇을 하나.** "제공하는 자산"의 정의는 이 한 곳에 있다.

```python
@property
def provided(self) -> tuple[CatalogAsset, ...]:
    return tuple(asset for asset in self.assets if asset.listed)

def get(self, ticker: str) -> CatalogAsset | None:
    return next((asset for asset in self.provided if asset.ticker == ticker), None)
```

- `@property`는 함수를 칸처럼 읽게 해 준다. `CATALOG.provided()`가 아니라 `CATALOG.provided`로 쓴다.
- `next(…, None)`은 "조건에 맞는 첫 번째, 없으면 `None`"이다.
- 입력과 출력 예: `CATALOG.get("005930.KS")` → 삼성전자 항목. `CATALOG.get("NVDA")` → `None`(파일에 없다). `CATALOG.get("XAU")` → `None`(파일에 있지만 `listed = false`). `CATALOG.get("005930.ks")` → `None`(대소문자를 구별한다).

**왜 이렇게 썼나.** 지운 종목과 숨긴 종목을 같은 질문 하나로 거른다. 입구마다 "지운 종목 목록"을 따로 들고 있으면 목록이 두 벌이 되고, 하나만 고치는 사고가 난다. 지운 종목의 이름을 어디에도 적지 않는 것도 사용자 결정이다(챗봇이 `테슬라`를 모르는 이름과 똑같이 대하게 하기 위해).

**버린 대안.** `get`은 모든 자산을 보고, 따로 `is_provided(ticker)`를 둔다. 그러면 `get`을 부르는 기존 코드(가격, 챗봇, 행 만들기)가 숨긴 자산을 계속 본다. 부르는 곳마다 두 함수를 같이 써야 하고 빠뜨리기 쉽다. 숨긴 자산까지 봐야 하는 곳은 지금 없으므로(파일 검사뿐), 그곳만 `CATALOG.assets`를 쓴다.

**함정.** `listed = false`의 뜻이 PR 1-C와 달라졌다. 1-C에서는 "화면 목록에서만 빠진다"였고 가격과 챗봇은 여전히 봤다. 1-D부터는 "제공하지 않는다"이고, 지운 것과 똑같이 다룬다. 다른 점은 하나다. 숨긴 자산은 파일에 남아 있어서 `listed = true` 한 줄로 돌아온다.

### 3-2. 입구 검사 함수: `provided_asset` (`backend/app/api/deps.py:16`, `:116-120`)

```python
NOT_PROVIDED_DETAIL = "제공하지 않는 자산입니다"

def provided_asset(ticker: str) -> CatalogAsset:
    entry = CATALOG.get(ticker)
    if entry is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=NOT_PROVIDED_DETAIL)
    return entry
```

**무엇을 하나.** FastAPI의 "의존성"(dependency)이다. 라우트가 `Depends(provided_asset)`라고 적으면, FastAPI가 라우트 본문을 돌리기 전에 이 함수를 먼저 부른다. 이 함수의 인자 이름이 `ticker`이므로 FastAPI는 주소의 `{ticker}` 값을 그대로 넣어 준다. 예외를 던지면 본문은 돌지 않고 그 응답이 나간다.

- 입력 `GET /api/market/history/NVDA` → 응답 `404 {"detail": "제공하지 않는 자산입니다"}`. 본문의 가격 조회는 돌지 않는다.
- 입력 `GET /api/market/history/005930.KS` → 검사 통과, 본문이 돈다.

**왜 404인가.** 클라이언트 입장에서 이 종목은 "없는 것"이다. 400(요청이 틀림)이나 410(사라짐)도 생각했다. 410은 "예전에 있었다"를 알려 주므로, 지운 종목과 처음부터 없는 종목을 다르게 대하게 된다. 그것은 "모르는 이름과 똑같이"라는 결정과 어긋난다.

**두 가지 붙이는 방법.**

```python
@app.get("/api/market/history/{ticker}", dependencies=[Depends(provided_asset)])
async def get_market_history(ticker: str, ...):
```

본문이 검사 결과를 쓰지 않을 때는 `dependencies=[...]`에 넣는다(`main.py:414`, `:419`).

```python
async def get_latest_report(
    ticker: str,
    current_user: User = Depends(require_report_access),
    _asset=Depends(provided_asset),
    ...
```

리포트 API(`main.py:506-511`)는 인자로 넣었다. 인자는 적힌 순서대로 풀리므로 **로그인과 구독 확인이 먼저**다. 로그인하지 않은 사람이 `/api/reports/NVDA`를 부르면 404가 아니라 401이 나온다. 그래서 "이 종목이 있는가"를 로그인 없이 알아낼 수 없다. `_asset`의 밑줄은 "받지만 쓰지 않는다"는 관례다.

**덤으로 풀린 것.** `latest-context`는 전에 주소 값을 정규식(`Path(pattern=...)`)으로 걸렀는데 밑줄을 받지 않아 `KTB_10Y`가 422였다. 목록 검사가 그 역할을 대신하므로 정규식을 지웠고, `KTB_10Y`가 200이 되었다(`test_retired_assets.py:188-196`).

### 3-3. 댓글 입구: `community.py:16-41`

댓글 주소에는 종목 코드(`/api/community/NVDA/comments`), 자산 행 번호(`/api/community/3/comments`), 이름표(`Samsung Electronics`)가 올 수 있다. 그래서 `provided_asset`을 그대로 쓰지 못하고 같은 질문을 하는 함수 셋을 두었다.

| 함수 | 하는 일 | 쓰는 곳 |
|---|---|---|
| `_provided_entry` (`:16-26`) | 숫자면 행에서 종목 코드를 꺼낸 뒤 `CATALOG.find`. 없으면 404 | 댓글 쓰기 |
| `_existing_asset` (`:29-32`) | 위 검사 뒤 행을 찾는다. 행이 없으면 `None` | 댓글 읽기, 고치기, 지우기 |
| `_get_comment_or_404` (`:35-40`) | 댓글 번호만 받는 길. 댓글 → 자산 행 → 목록 순서로 확인 | 좋아요, 신고, 고치기, 지우기 |

**함정.** 좋아요와 신고(`/api/community/comments/{id}/like`)는 주소에 종목이 없다. 종목 검사를 주소에만 걸면 이 두 길이 빠진다. 그래서 댓글에서 거꾸로 종목을 찾는다. 이 길은 "댓글을 찾을 수 없습니다"로 답한다. 댓글이 없는 것과 구별하지 않는다.

**바뀐 것.** 전에는 읽기 길도 "없으면 만든다"(`_resolve_or_create_asset_for_comment`)였다. 이제 행을 만드는 길은 댓글 쓰기 하나다. 행이 아직 없는 제공 자산의 댓글 목록은 `[]`이다(`test_retired_assets.py:198-205`).

### 3-4. 서비스 안의 같은 검사

입구가 HTTP가 아닌 곳은 서비스 함수가 직접 `CATALOG.get`을 부른다.

| 곳 | 하는 일 |
|---|---|
| `favorite_service.py:22` | 즐겨찾기 응답에 `provided` 칸. 화면이 "제공 종료"를 그릴 근거 |
| `favorite_service.py:47-48` | 즐겨찾기 더하기를 거절한다(`ValueError` → 400) |
| `favorite_service.py:107-108` | 로그인 전 즐겨찾기를 가져올 때 건너뛴다 |
| `notification_service.py:734-735` | 즐겨찾기 요약에서 세지도 적지도 않는다. 값이 아직 없는 제공 자산은 그대로 "확인 중" |
| `notification_service.py:790` | 쓰이지 않는 알림 함수(`evaluate_notifications`)도 같은 거름. 누가 다시 부르기 시작해도 새지 않게 |
| `chat_service.py:547-554` | `_context_ticker`: 지금 보는 화면(`/detail/NVDA`)이나 문맥의 종목이 제공 자산일 때만 그 종목으로 친다. 아니면 모르는 종목처럼 답한다 |
| `chat_tools.py:27`, `:229-244` | 챗봇의 묶음 안내, 후보, 별명, 가격 캐시를 제공 자산에서만 만든다 |
| `market_service.py:151-168` | 가격과 뉴스를 모을 종목. 제공 자산만 모은다 |
| `ai_service.py:735-737` | 리포트 만들기. 다른 무엇을 읽기 전에 목록 검사(스케줄러도 같은 길) |
| `asset_catalog.py:116-119` | `get_or_create_asset`: 제공하지 않는 종목의 새 행을 만들지 않는다 |

### 3-5. 화면

| 곳 | 하는 일 |
|---|---|
| `frontend/src/pages/AssetDetail.jsx:68`, `:72`, `:97` | `asset`(목록에 있는가)이 없으면 리포트, 댓글, 최신 소식을 요청하지 않는다 |
| `AssetDetail.jsx:272-290` | 순서: 목록 불러오는 중 → 목록에 없음("제공하지 않는 자산입니다.") → 시세 불러오는 중 → 시세 없음 |
| `MarketSnapshot.jsx:74-80` | 같은 문구. 이 화면은 전체 가격 목록(`/api/market/prices`)만 읽고, 그 목록에는 제공 자산만 있다 |
| `MyPage.jsx`, `CategoryView.jsx` 즐겨찾기 | 목록에 없는 즐겨찾기는 이름 + "제공 종료", 상세 링크 없음, 지우기 단추는 그대로 |

목록 요청이 실패하면(`status === "failed"`) 모든 자산이 "없는 것"처럼 보인다. 그때는 예전 문구("해당 티커의 시세 데이터가 없습니다.")를 둔다. 서버가 잠시 안 될 때 "제공하지 않는 자산"이라고 잘못 말하지 않기 위해서다.

## 4. 쓰는 곳 (읽는 순서)

1. `backend/app/services/asset_catalog.py:85-100`: 기준(`provided`, `get`, `find`)
2. `backend/app/api/deps.py:16`, `:116-120`: 입구 검사
3. `backend/app/main.py:414-421`, `:506-511`: 붙인 곳
4. `backend/app/api/community.py:16-41`: 댓글의 세 길
5. `backend/app/services/favorite_service.py:14-48`, `:100-112`: 즐겨찾기
6. `backend/app/services/notification_service.py:725-745`: 요약 알림
7. `backend/app/services/chat_service.py:547-558`: 챗봇의 문맥 종목
8. `frontend/src/pages/AssetDetail.jsx:272-290`, `frontend/src/pages/MyPage.jsx`의 즐겨찾기 칩
9. 테스트 `backend/tests/test_retired_assets.py` (설명은 `docs/study/tests/test_retired_assets.md`)

## 5. 바뀐 역사

- PR 1-D(브랜치 `refactor/stage1-d-retire-us-assets`): 처음 만듦.

## 6. 알려진 한계

- 종목 코드는 대소문자를 구별한다. `/detail/005930.ks`는 "제공하지 않는 자산입니다"이다. 전에도 리포트 API는 같은 이유로 404였다.
- 숨긴 금의 즐겨찾기도 "제공 종료"로 보인다. 돌아올 자산이라 문구가 정확하지 않다. 문구를 둘로 나눌지는 단계 2에서 정한다.
- `/category/commodities`는 주소로 직접 열면 빈 목록(제목 `Assets`)이 보인다. 메뉴에서는 빠졌다.
- 지운 13종의 DB 행은 남아 있다. 지우는 일은 따로 승인을 받는다.

## 7. 고칠 때 볼 것

- **종목을 받는 새 라우트를 만들면** `Depends(provided_asset)`를 붙이고, `test_retired_assets.py`의 "모든 길" 테스트에 그 주소를 더한다. 붙이지 않아도 다른 테스트는 깨지지 않는다.
- `get`/`find`가 `self.provided`를 보는 줄(`asset_catalog.py:94`, `:97`)을 `self.assets`로 바꾸면 숨긴 금이 모든 길에서 돌아온다. `test_retired_assets.py`의 `hidden-XAU` 경우가 실패한다.
- 리포트 API에서 `_asset` 인자를 `current_user` 앞으로 옮기면 로그인 없이 종목의 존재를 알 수 있다.

## 8. 검수할 때 볼 것

- 종목을 받는 길을 모두 찾았나? 주소에 종목이 없는 길(댓글 번호, 챗봇의 현재 화면, 스케줄러)은?
- 검사가 본문보다 먼저 도나? 본문이 DB를 읽은 뒤에 막으면 읽기 자체는 일어난다.
- 거절하는 응답이 "지운 종목"과 "없는 종목"을 구별해 주지는 않나?
- 지운 자료가 다시 보이는 길이 화면 말고 알림, 챗봇, 내보내기에 있지 않나?

## 9. 스스로 답해 볼 질문

1. `provided_asset`은 왜 `async`가 아닌가? `async`로 바꾸면 달라지는 것이 있나?
2. 좋아요 길에서 "댓글을 찾을 수 없습니다"와 "제공하지 않는 자산입니다" 가운데 무엇이 맞나?
3. 금을 다시 보이게 하려면 어느 줄을 바꾸고, 어느 테스트를 고쳐야 하나?
4. 즐겨찾기 요약에서 지운 종목을 "확인 중"으로 두면 사용자에게 무엇이 잘못 전해지나?
