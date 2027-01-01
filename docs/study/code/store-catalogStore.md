# `frontend/src/store/catalogStore.js` 와 이 목록을 읽는 화면들

## 한 줄 요약

화면이 보일 자산(이름, 메뉴, 첫 화면 카드, 즐겨찾기 검색 목록)을 백엔드의 자산 목록 API(`GET /api/market/catalog`)에서 한 번 받아 앱 전체가 나눠 쓴다. 이 모듈이 없으면 자산 하나를 숨기거나 더할 때 프론트 파일 일곱 곳(`constants.js`, `Home.jsx`, `MarketSnapshot.jsx`, `Header.jsx`, `App.jsx`, `AssetDetail.jsx`, `MyPage.jsx`)을 같이 고쳐야 한다.

## 생긴 계기

- 단계 1(토대) 설계서 3.1절과 4절의 PR 1-C 줄: `docs/harness/records/project/stage1-foundation-design-2026-12-22.md:50-90`, `:165`
- 같은 설계의 독립 검토 S1(표시 형식은 건드리지 않는다), S3(비교가 받지 못하는 곳), N2(묶음에 메뉴 이름이 없다): `docs/harness/records/project/evidence/stage1-2026-12-22/review.md:25-35`, `:52`
- 백엔드 쪽(PR 1-B)의 설명: `docs/study/code/services-asset_catalog.md`

PR 1-C 전에는 프론트가 자산 목록의 사본을 여러 벌 들고 있었다.

| 있던 곳 | 담던 것 |
|---|---|
| `utils/constants.js`의 `ASSET_NAMES` (90줄) | 종목 코드와 영어 이름표를 화면 이름으로 바꾸는 표. 백엔드에 없는 종목(`SOL-USD`, `CL=F`, `^TNX` 등)도 있었다 |
| `pages/Home.jsx`의 `targetIndices` | 첫 화면 카드 넷. 가격을 **영어 이름표**(`"S&P 500"`, `"USDKRW"`)로 찾았다 |
| `pages/MarketSnapshot.jsx`의 `SNAPSHOT_META` | 지수 넷의 스냅샷 화면 카드(어느 묶음으로 가는지, 설명 문장) |
| `components/Header.jsx`의 `navItems` | 메뉴의 묶음 다섯 |
| `App.jsx`의 `CategoryWrapper` 안 `map` | 묶음 화면의 제목 여섯 |
| `pages/AssetDetail.jsx`의 `useState("us_top10")` | 묶음을 모를 때의 기본 묶음 |
| `pages/MyPage.jsx`의 `fallbackAssets` | 즐겨찾기 검색 목록의 대체 목록(= `ASSET_NAMES` 전체) |

## 구성 요소

### 1. 목록 API가 주는 것 (백엔드, `backend/app/main.py:381-408`)

요청과 응답의 예(일부):

```text
GET /api/market/catalog
```

```json
{
  "groups": [
    {"key": "macro", "label": "주요 지수·환율", "order": 1, "menu": null, "title": "주요 지표/환율"},
    {"key": "kr_top10", "label": "한국 주식 TOP10", "order": 2, "menu": "한국 주식", "title": "KR TOP 10"}
  ],
  "assets": [
    {"ticker": "^KS11", "name": "KOSPI", "label": "KOSPI", "group": "macro", "order": 1, "home": 1,
     "snapshot": {"group": "kr_top10", "title": "한국 주식 대쉬보드", "description": "KOSPI와 함께 국내 대표 종목 흐름을 확인합니다."}},
    {"ticker": "KRW=X", "name": "원/달러 환율", "label": "USDKRW", "group": "macro", "order": 3, "home": 3,
     "display_name": "USD/KRW", "snapshot": {"group": "macro", "title": "주요 지수·환율 대쉬보드", "description": "..."}},
    {"ticker": "005930.KS", "name": "삼성전자", "label": "Samsung Electronics", "group": "kr_top10", "order": 1, "home": 0}
  ]
}
```

이번 PR에서 더한 칸:

| 칸 | 어디 | 뜻 | 화면 |
|---|---|---|---|
| `menu` | 묶음 | 위쪽 메뉴에 보일 이름. 없으면(`null`) 메뉴에 없다 | `Header.jsx` |
| `title` | 묶음 | 묶음 화면(`/category/<key>`)의 제목 | `CategoryView.jsx` |
| `display_name` | 자산 | 화면에 보일 이름. **영어 이름표(`label`)와 다를 때만 온다** | 묶음 화면, 상세, 스냅샷, 즐겨찾기 |
| `snapshot` | 자산 | 스냅샷 화면(`/market/<ticker>`) 아래 카드: 갈 묶음, 제목, 설명. 없으면 "전체 자산 대쉬보드" 카드 | `MarketSnapshot.jsx` |

그리고 **보이는 자산이 하나도 없는 묶음은 `groups`에서 빠진다**(`main.py:399-403`). PR 1-D에서 금을 `listed = false`로 하자 금 하나뿐인 "원자재" 메뉴가 따로 고치지 않아도 사라졌다(검증 스크린샷으로 확인).

**왜 `display_name`은 다를 때만 오나.** 이미 있는 테스트(`test_asset_catalog.py:253-260`)가 삼성전자의 응답을 칸 여섯 개 그대로 비교한다. 이 PR은 기존 테스트를 고치지 않기로 했으므로, 모든 자산에 새 칸을 붙이면 그 테스트가 깨진다. 그래서 "없으면 `label`과 같다"는 규칙을 두고, 프론트가 받는 순간 한 번 채운다(아래 2절의 `toEntry`).

**왜 첫 화면 카드의 제목은 `name`인가.** PR 1-C 당시 카드 제목은 `S&P 500`, `Nasdaq100`, `원/달러 환율`, `KOSPI`였고 목록의 `name`이 정확히 이 넷이었다. 새 칸을 만들지 않았다. PR 1-D에서 카드는 `KOSPI`, `KOSDAQ`, `원/달러 환율`, `한국 10년물 국고채`가 되었다. 바꾼 것은 `home` 숫자뿐이다.

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| 응답의 모든 자산에 `display_name`을 늘 넣는다 | 기존 테스트가 깨진다(위) |
| 스냅샷 카드의 제목을 묶음 이름에서 만든다(`"미국 주식" + " 대쉬보드"`) | 주요 지수 묶음은 메뉴 이름이 없어서 규칙이 둘로 갈린다. 제목을 자료로 적는 편이 읽기 쉽다 |
| 스냅샷의 세 값을 따로 된 칸 셋(`snapshot_group` 등)으로 | 셋 중 하나만 적는 실수를 막을 수 없다. 한 묶음(`{ group, title, description }`)으로 두면 셋이 다 있어야 앱이 켜진다(`asset_catalog.py:33-36`) |

### 2. 스토어 `catalogStore.js`

전체가 35줄이다. 줄마다 본다.

```js
let request = null;
```

모듈 안의 변수 하나다. 목록 요청을 한 번만 보내려고 둔다(아래 `??=`).

```js
const toEntry = (asset) => ({ ...asset, displayName: asset.display_name ?? asset.label });
```

- `(asset) => (...)`는 화살표 함수다. `function (asset) { return ...; }`와 같다. 돌려줄 값이 객체면 `{}`를 `()`로 한 번 감싼다. 안 감싸면 `{`를 함수 본문의 시작으로 읽는다.
- `...asset`은 펼치기(spread)다. `asset`의 칸을 모두 새 객체에 복사한다. 그 뒤에 `displayName`을 더한다.
- `a ?? b`는 "a가 `null`이나 `undefined`면 b"다. `||`와 달리 빈 문자열이나 0은 그대로 둔다.

이 함수가 **경계에서 한 번** `displayName`을 채우므로, 화면 코드는 `asset.displayName`만 읽으면 된다. 화면마다 `display_name ?? label`을 쓰면 규칙이 여러 곳에 생긴다.

```js
const useCatalogStore = create((set) => ({
  status: "loading",
  groups: [],
  assets: [],
  byTicker: {},
  load: () => { ... },
}));
```

- `create`는 zustand(작은 상태 관리 라이브러리)의 함수다. 이 앱의 다른 스토어(`authStore`, `favoriteStore`, `subscriptionStore`)도 같은 방식이다. 넘기는 함수는 처음 상태와 그 상태를 바꾸는 함수들을 돌려준다. `set({...})`을 부르면 상태가 바뀌고, 그 상태를 읽는 컴포넌트가 다시 그려진다.
- `status`는 세 값 가운데 하나다: `"loading"`(받는 중), `"ready"`(받음), `"failed"`(실패). 처음 값이 `"loading"`인 이유: 앱이 켜지자마자 `App.jsx`가 `load()`를 부르므로, 첫 화면이 그려질 때 이미 받는 중이다. `"idle"`(아직 안 부름)이라는 네 번째 값을 두면 화면마다 그 값도 "받는 중"처럼 다뤄야 한다.
- `byTicker`는 종목 코드를 열쇠로 한 사전이다. `byTicker["XAU"]`처럼 바로 찾는다. 배열을 매번 `find`로 훑지 않으려고 받는 순간 한 번 만든다.

```js
load: () => {
  request ??= apiClient.get("/api/market/catalog").then(
    ({ data }) => { ... set({ status: "ready", ... }); },
    (error) => { console.error(...); set({ status: "failed" }); }
  );
  return request;
},
```

- `a ??= b`는 "a가 `null`이나 `undefined`일 때만 a에 b를 넣는다"다. 두 번째로 부르면 `request`에 이미 요청이 있으므로 새 요청을 보내지 않는다.
- 왜 두 번 불리나: `main.jsx`가 앱을 `<StrictMode>`로 감싼다. 개발 서버에서 StrictMode는 버그를 찾으려고 `useEffect`를 일부러 두 번 돌린다. 이 장치가 없으면 개발 중에는 목록을 두 번 받는다. 검증에서 한 화면을 열 때 목록 요청이 한 번인 것을 확인했다(아래 "확인한 것").
- `.then(성공일 때, 실패일 때)`는 요청(Promise)이 끝난 뒤 부를 함수 둘을 건다. `({ data })`는 응답 객체에서 `data` 칸만 꺼내는 구조 분해다. `response => response.data`와 같다.
- `Object.fromEntries([[열쇠, 값], ...])`는 `[열쇠, 값]` 쌍의 배열을 사전으로 바꾼다.

**실패하면 무엇이 보이나.** 이 앱은 가격 요청(`/api/market/prices`)이 실패하면 화면마다 "빈 상태"를 보인다: 첫 화면은 카드 없이 뉴스만, 묶음 화면은 빈 목록, 상세는 "해당 티커의 시세 데이터가 없습니다." 목록 요청의 실패도 똑같이 다룬다. `status`가 `"failed"`가 되면 `assets`가 빈 배열이므로 화면은 그 빈 상태를 보인다. 메뉴에는 "홈"과 "요금제"만 남는다. 다시 시도하는 장치는 두지 않았다. 가격 요청에도 없다.

**받는 중에는 무엇이 보이나.** 가격을 쓰는 네 화면(첫 화면, 묶음, 스냅샷, 상세)은 원래 있던 "불러오는 중" 문구를 목록을 받을 때까지 이어서 보인다(`isLoading || catalogStatus === "loading"`). 메뉴는 목록이 올 때까지 "홈"과 "요금제"만 보이다가 묶음 다섯이 붙는다. 마이페이지의 즐겨찾기 검색은 목록이 올 때까지 비어 있다. 예전에는 받는 동안 `ASSET_NAMES`의 앞 여덟 개(백엔드에 없는 `USDKRW` 같은 열쇠 포함)를 잠깐 보였다.

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| `constants.js`의 표를 남기고 목록과 맞춰 둔다 | 자산 하나를 숨기려면 여전히 프론트를 고쳐야 한다. 이 PR의 목적과 반대다 |
| 빌드할 때 `assets.toml`을 프론트 묶음에 넣는다(예: Vite가 파일을 읽어 JSON으로) | 백엔드와 프론트가 다른 때에 배포되면 둘이 다른 목록을 본다. 목록을 바꿀 때마다 프론트를 다시 빌드해야 한다. 프론트가 저장소의 백엔드 폴더 구조에 묶인다. 대신 요청 하나가 는다(응답 본문 약 5KB. 검증 환경에서 잰 값) |
| 화면마다 목록을 따로 받는다 | 같은 요청이 화면을 옮길 때마다 나간다. 메뉴는 모든 화면에 있으므로 어차피 앱 전체가 하나를 나눠 써야 한다 |
| React Context로 나눠 쓴다 | 이 앱은 나눠 쓰는 상태를 모두 zustand로 둔다. 한 가지 방식만 있는 편이 읽기 쉽다 |
| 목록을 받기 전에는 앱 전체를 그리지 않는다 | 로그인, 요금제처럼 목록과 상관없는 화면까지 기다리게 된다 |

**함정.**

- zustand에서 `useCatalogStore((state) => ...)`의 함수(selector)는 **이미 있는 값을 그대로** 돌려줘야 한다. `state.assets.filter(...)`처럼 부를 때마다 새 배열을 만들어 돌려주면, zustand 5는 "값이 바뀌었다"고 보고 다시 그리기를 끝없이 되풀이한다. 그래서 화면은 `state.assets`를 그대로 꺼낸 뒤 `useMemo`로 거른다. `state.groups.find(...)`나 `state.byTicker[ticker]`는 이미 있는 객체를 돌려주므로 괜찮다.
- `request`는 모듈 변수라서 테스트나 개발 중 핫 리로드에서 초기화되지 않을 수 있다. 앱을 새로 고치면 초기화된다.

### 3. 작은 함수 둘 `utils/constants.js`

```js
export const resolveAssetName = (byTicker, ticker) => byTicker[ticker]?.displayName ?? formatTicker(ticker);
```

- `a?.b`는 "a가 `null`이나 `undefined`면 b를 읽지 말고 `undefined`"다. 목록에 없는 종목이면 `byTicker[ticker]`가 `undefined`이므로 오류 없이 다음 `??`로 간다.
- 목록에 없는 종목(예: 즐겨찾기에 남은 옛 종목)은 종목 코드에서 `.KS`를 뗀 것을 보인다. 예전 `resolveAssetName`의 마지막 대체 규칙과 같다.
- 쓰는 곳은 즐겨찾기 둘(묶음 화면의 옆 칸, 마이페이지의 칩)이다. 다른 화면은 자산 항목을 이미 들고 있어서 `asset.displayName`을 바로 읽는다.

```js
export const pricesByTicker = (payload) =>
  Object.fromEntries(
    Object.values(payload || {}).flatMap((group) => Object.values(group || {}).map((info) => [info.symbol, info]))
  );
```

가격 응답은 `{묶음: {영어 이름표: 가격}}` 모양이다. 이 함수는 그것을 `{종목 코드: 가격}`으로 편다.

```text
입력: {"macro": {"S&P 500": {"symbol": "^GSPC", "price": 5278.4, ...}, "USDKRW": {"symbol": "KRW=X", ...}}, "bonds": {...}}
출력: {"^GSPC": {"symbol": "^GSPC", "price": 5278.4, ...}, "KRW=X": {...}, ...}
```

- `Object.values(사전)`은 값만 모은 배열이다.
- `flatMap`은 `map`한 뒤 한 겹 편다. 묶음마다 `[[코드, 가격], ...]` 배열이 나오는데, 그것을 한 배열로 잇는다.

**왜 영어 이름표가 아니라 종목 코드로 찾나.** 설계서 3.1절: 이름표는 가격 응답의 열쇠일 뿐이고 단계 2에서 응답 모양이 바뀐다. 예전 첫 화면은 `"USDKRW"`라는 이름표를 코드에 적어 두고 찾았다. 이름표를 바꾸면 카드가 말없이 사라졌다(`if (!data) return null`). 종목 코드는 목록의 열쇠라서 바뀌지 않는다. 그리고 첫 화면 카드가 `macro` 묶음에만 있어야 한다는 제약도 사라진다. 설계서 6절의 새 카드(국고채 10년)는 `bonds` 묶음에 있다.

**함정.** 파일 이름이 `constants.js`이지만 이제 상수가 없다. 파일 삭제와 이름 바꾸기는 승인을 받아야 해서(`CLAUDE.md` 금지 4번) 이름을 그대로 두었다.

### 4. 화면마다 바뀐 것

| 화면 | 예전 | 지금 |
|---|---|---|
| `App.jsx:35-39` | 묶음 제목 표 | 앱이 켜질 때 `loadCatalog()` 한 번. `CategoryWrapper`는 묶음 열쇠만 넘긴다 |
| `Header.jsx:12-18` | 메뉴 다섯 줄 | `menu`가 있는 묶음을 목록 순서대로 |
| `Home.jsx:15-20, 68-72` | 카드 넷을 적은 배열, 가격은 `macro` 묶음에서 이름표로 | `home`이 0이 아닌 자산을 `home` 순서로. 가격은 종목 코드로 |
| `CategoryView.jsx:18-46` | 가격 응답의 그 묶음을 그대로 | **목록의 그 묶음 자산** 가운데 가격이 있는 것. 정렬(시가총액 큰 순)은 같다 |
| `MarketSnapshot.jsx:11-26, 39-41` | 지수 넷의 카드 표 | 자산의 `snapshot`이 있으면 그것, 없으면 예전과 같은 "전체 자산 대쉬보드" 카드 |
| `AssetDetail.jsx:28-29, 300, 363` | 가격 응답에서 찾은 묶음, 못 찾으면 `"us_top10"` | 목록의 `asset.group` |
| `MyPage.jsx:52-54, 114-117` | 가격 응답 전체를 펴서 검색 목록, 실패하면 `ASSET_NAMES` 전체 | 목록의 자산. 가격 요청은 이제 마이페이지에서 보내지 않는다 |

**목록에 없는 종목의 상세와 스냅샷.** PR 1-C에서는 상세(`/detail/<ticker>`)와 스냅샷(`/market/<ticker>`)이 목록에 없는 종목에 "시세 데이터가 없습니다"를 보였다. 이름과 묶음을 목록에서 가져오므로, 목록에 없으면 보일 이름도 서식(통화 기호)을 정할 묶음도 없다. PR 1-D에서 이 자리의 문구를 "제공하지 않는 자산입니다."로 바꿨다(`AssetDetail.jsx:276-282`, `MarketSnapshot.jsx:74-80`, 설계서 3.2절). 목록 요청이 실패했을 때(`status === "failed"`)만 예전 문구를 둔다. 상세 화면은 목록에 없는 종목의 리포트, 댓글, 최신 소식을 요청하지도 않는다(`AssetDetail.jsx:72`, `:97`). 자세한 것은 `docs/study/code/api-deps.md`.

**일부러 바꾸지 않은 것: 표시 형식.** 설계서 3.6절과 검토 S1에 따라 가격의 서식은 그대로다.

- `assetCategories.js`의 `getUiCategory`는 그대로 묶음 열쇠와 종목 코드로 서식 분류를 정한다. 그래서 한국 주식에 ₩가 없고, 코스닥(`^KQ11`)은 미국 주식 서식이다.
- 원/달러(`KRW=X`)의 등락을 숨기는 조건(`CategoryView.jsx:62`, `AssetDetail.jsx:295`, `MarketSnapshot.jsx:68`)은 그대로 종목 코드를 본다. 첫 화면만 예전에 카드마다 적던 `hideChange` 대신 서식 분류가 `FX`인지를 본다. `FX`로 분류되는 자산은 `KRW=X` 하나라서 결과가 같다.
- 스냅샷의 서식 분류: 예전 표에 있던 넷은 `getUiCategory`로 구한 값이 예전 값과 같다. 표에 없던 종목은 예전처럼 `US_STOCK`이다(`FALLBACK_META`). PR 1-D에서 국고채 10년이 첫 화면 카드가 되면서 이것이 드러났다. 스냅샷 카드가 없으면 `/market/KTB_10Y`가 금리를 `%` 없이 `3.48`로 그렸다. 서식 규칙은 고치지 않고 `KTB_10Y`와 `^KQ11`에 `snapshot`을 적어(`assets.toml:63`, `:236`) 분류가 `getUiCategory`에서 오게 했다. 이제 `3.448%`로 보인다.

## 확인한 것

검증 스킬(`verify-ai-invest`)로 일회용 앱을 띄워 `main`과 이 PR에서 같은 경로를 눌렀다. 첫 화면, 묶음 화면 여섯, 스냅샷 다섯, 상세 일곱, 즐겨찾기를 더한 뒤의 마이페이지(빈 검색, "Treasury" 검색, XAU 추가), 즐겨찾기가 있는 묶음 화면. 스크린샷과 접근성 스냅샷이 상세 화면의 "기준 시각" 한 줄 말고는 같았다. 그 한 줄은 `main`을 두 번 돌려도 다르다(요청한 시각이다).

목록에서 S&P 500, 비트코인, 이더리움을 `listed = false`로 바꾸고 프론트는 고치지 않은 채 띄웠다. 첫 화면에서 S&P 500 카드, 주요 지수 묶음에서 S&P 500, 메뉴에서 "암호화폐", 즐겨찾기 검색에서 "S&P"와 "Bitcoin"이 사라졌다. 가격 응답에는 셋이 그대로 있었다.

## 쓰는 곳

위 4절의 표.

## 바뀐 역사

- PR 1-C (2026-12-22): 새로 만들었다. 같은 PR에서 `ASSET_NAMES`, `targetIndices`, `SNAPSHOT_META`, 메뉴 표, 묶음 제목 표, 기본 묶음, 즐겨찾기 대체 목록을 지웠다.

## 알려진 한계

- (PR 1-D에서 풀림) 첫 화면의 "세계 주요 글로벌 뉴스"는 `/api/market/news`를 그대로 보인다. PR 1-C에서는 이 응답이 목록에 없는 자산의 뉴스도 담아서, S&P 500을 숨겨도 그 뉴스 한 줄이 남았다. PR 1-D에서 뉴스를 모을 종목을 제공 자산으로 좁혀(`market_service.py:158-168`) 지운 자산과 숨긴 자산의 뉴스가 나오지 않는다(검증 스크린샷으로 확인).
- 목록에 없는 종목의 즐겨찾기는 PR 1-D부터 저장된 이름(`favorite.name`, 없으면 종목 코드)과 "제공 종료" 표시로 보인다. 상세로 가는 링크는 없고 지우기 단추는 있다(`MyPage.jsx:595-604`, `CategoryView.jsx:149-171`).
- (2026-12-26에 풀림) 쓰이지 않던 컴포넌트 `PriceCard.jsx`, `TickerChips.jsx`, `SparklineChart.jsx`를 지웠다. 예전 모양(`resolveAssetName(티커, 대체 이름)`)으로 부르고 있었고 어디서도 import하지 않아 빌드에 들어가지 않았다. 사용자가 삭제를 승인했다. 되살리려면 git 기록에서 꺼낸다.
- 목록 요청이 실패하면 다시 시도하지 않는다. 새로 고쳐야 한다.
- 프론트에는 테스트가 없다. 확인은 스크린샷 비교에 기댄다.

## 고칠 때 볼 것

- 자산을 숨길 때: `assets.toml`의 `listed = false` 한 줄. 프론트는 고치지 않는다. 숨긴 자산은 화면뿐 아니라 가격, 뉴스, 챗봇, 모든 API에서 빠진다(PR 1-D).
- 첫 화면 카드를 바꿀 때: `home` 숫자. 그 자산의 스냅샷 카드가 필요하면 `snapshot = { group, title, description }`을 적는다. 없으면 "전체 자산 대쉬보드" 카드가 나온다.
- 묶음을 메뉴에서 뺄 때: 그 묶음의 `menu`를 지운다.
- 표시 이름이 영어 이름표와 다를 때만 `display_name`을 적는다.
- 화면에서 `useCatalogStore`의 selector로 새 배열이나 객체를 만들지 않는다(2절 함정).

## 검수할 때 볼 것

- 프론트에 종목 코드나 이름을 문자열로 적은 새 코드가 생겼나? 목록의 칸으로 옮길 수 있는지 묻는다.
- 새 화면이 가격 응답의 묶음을 그대로 그리나? 그러면 `listed = false`가 그 화면에 닿지 않는다. 목록에서 출발해 가격을 붙여야 한다.
- 목록을 받는 중과 실패를 그 화면이 어떻게 보이나?
- 서식을 바꾸는 변경이 "화면이 같다"는 PR에 섞여 있지 않나?

## 스스로 답해 볼 질문

1. `CategoryView`가 가격 응답의 묶음을 그대로 그리면 `listed = false`인 자산은 어떻게 되나?
2. `catalogStore`의 처음 `status`를 `"idle"`로 두면 첫 화면은 처음 그려질 때 무엇을 보이나?
3. `useCatalogStore((state) => state.assets.filter((asset) => asset.home))`라고 쓰면 무슨 일이 생기나?
4. 빌드할 때 목록을 넣는 방식에서, 백엔드만 다시 배포해 자산 하나를 숨기면 화면은 어떻게 되나?
5. 금을 숨기면 메뉴의 "원자재"는 왜 사라지나? 어디서 정하나? `/category/commodities`를 주소로 직접 열면 무엇이 보이나?

## 읽는 순서

1. `backend/app/catalog/assets.toml:1-37`: 묶음 다섯과 `menu`, `title`
2. `backend/app/catalog/assets.toml:39-78`: 지수와 원/달러의 `home`, `display_name`, `snapshot`
3. `backend/app/services/asset_catalog.py:25-52`: 새 칸의 모델, `:75-77` 검사
4. `backend/app/main.py:380-404`: 목록 API
5. `frontend/src/store/catalogStore.js`: 받아 두기
6. `frontend/src/utils/constants.js`: 이름 찾기, 가격 펴기
7. `frontend/src/App.jsx:35-39`, `frontend/src/components/Header.jsx:12-18`
8. `frontend/src/utils/homeRows.js`의 `buildIndexCells`(2027-01-01의 D3 홈부터. 그 전에는 `Home.jsx` 안에 있었다. 설명은 `utils-homeRows.md`)
9. `frontend/src/pages/CategoryView.jsx:18-48`
10. `frontend/src/pages/MarketSnapshot.jsx:11-26, 39-74`
11. `frontend/src/pages/AssetDetail.jsx:28-29, 68-72, 97, 272-290`
12. `frontend/src/pages/MyPage.jsx:52-54, 114-117, 588-615`
13. `backend/tests/test_asset_catalog_screen_fields.py`: 새 칸의 테스트. 설명은 `docs/study/tests/test_asset_catalog_screen_fields.md`
