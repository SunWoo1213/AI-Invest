# 디자인 D3 학습 기록: 홈 화면 (2027-01-01)

브랜치 `pr-design-d3/home`. 기준은 `pr-fix/home-zero-change`(`16bd0e3`, 홈의 0% 버그 수정)이다. 설계서는 `design-d3-home-plan-2027-01-01.md`이고 아래에서 "설계 4.2절"처럼 가리킨다.

| 커밋 | 담은 것 |
|---|---|
| `739acc9` | 설계서. 파일 1개 |
| `c3b768f` | 색 역할 `rise-soft`, `fall-soft`와 대비 검사의 새 쌍. 파일 3개 |
| `6a400f8` | `utils/homeRows.js`와 테스트. 파일 2개 |
| `9d6f69a` | `pages/Home.jsx`의 새 구성, 검증 스킬의 문서 둘. 파일 3개 |

넷을 합쳐 바뀐 파일은 9개, 더한 줄 537, 뺀 줄 75다(`git diff --stat 16bd0e3 9d6f69a`).

## 1. 문제

설계 2절과 같다.

- 홈에 관심 종목이 없었다. 홈에서 상세로 가는 길이 지수 카드 넷뿐이었다.
- 분야 목록으로 가는 길이 머리글의 메뉴뿐이었다.
- 지수 카드가 `Card onClick`이라 키보드로 닿지 않았다.
- `link`가 없는 뉴스도 `href="#"`인 새 탭 링크였다.

## 2. 선택지와 선택

시안 A(시세판형)와 B(브리핑형) 가운데 사용자가 A를 골랐다(설계 3절). 아래는 구현하면서 정한 것이다.

### 2.1 줄을 만드는 곳

| 선택지 | 판단 |
|---|---|
| **순수 함수(`homeRows.js`)가 줄을 만들고 화면은 그린다** | **골랐다.** 경우 넷과 "시세가 있다"의 기준을 테스트할 수 있다(설계 4.2절) |
| 화면 안에서 조건을 적는다 | 고르지 않았다. 이 저장소의 프론트 테스트는 화면을 그리지 못한다 |

함수는 글자까지 만들어 돌려준다(`priceText`, `change.text`). 화면에 남는 판단은 "있으면 그린다"뿐이다.

### 2.2 옅은 바탕의 값

`rise`, `fall` 글자가 놓일 알약의 바탕이다. 글자색의 대비는 4.5:1을 넘어야 한다. 같은 식(`tokens.contrast.test.js`)을 `node`로 돌려 쟀다.

| 바탕 후보 | 라이트 `rise` | 라이트 `fall` |
|---|---|---|
| 흰색 `#ffffff` (천장) | 5.35 | 5.95 |
| `surface-inset` `#f2f4f6` (이미 쓰는 쌍) | 4.86 | 5.39 |
| `red-10` `#fdeaea` (있던 값) | 4.62 | |
| **`red-5` `#fff1f1`** | **4.87** | |
| **`blue-10` `#ecf2fe`** | | **5.30** |

| 바탕 후보 | 다크 `rise` | 다크 `fall` |
|---|---|---|
| `surface` `#1a1f26` | 6.00 | 6.66 |
| **`red-95` `#3a1c1f`** (있던 값) | **5.57** | |
| **`blue-95` `#1a2a44`** | | **5.79** |
| `#1c2e4d` | | 5.45 |

- 라이트의 빨강은 흰 바탕에서도 5.35다. 바탕에 색을 넣을수록 내려간다. `red-10`은 4.62라 여유가 0.12뿐이어서 더 옅은 `red-5`를 새로 두었다. 4.87은 이미 검사되는 `rise`/`surface-inset`(4.86)과 같은 수준이다.
- 대가: `red-5`는 흰 카드 위에서 옅다. 알약이 잘 보이는지는 화면에서 봐야 한다(5절 "하지 않은 확인").
- 다크의 `rise-soft`는 있던 `red-95`를 쓴다. `danger-soft`와 같은 값이다.

### 2.3 줄 위에 마우스를 올렸을 때

| 선택지 | 판단 |
|---|---|
| `CARD_INTERACTIVE`(`hover:bg-surface-raised`와 테두리) | 고르지 않았다. 라이트에서 `surface-raised`와 `surface`가 둘 다 흰색이라 카드 안의 줄에서는 아무것도 바뀌지 않는다. 줄에는 테두리도 없다 |
| **`hover:bg-surface-inset`** | **골랐다.** 두 모드에서 `surface`와 값이 다르다. 그 위의 글자 쌍(`text`, `text-muted`, `text-subtle`, `rise`, `fall`, `star`)이 모두 대비 검사에 있다 |

대가: `flat` 알약의 바탕도 `surface-inset`이라 마우스를 올린 줄에서는 알약의 윤곽이 사라진다. 글자는 그대로 읽힌다.

### 2.4 초점 테두리

지수 띠와 목록의 카드는 `overflow-hidden`이다(둥근 모서리 밖으로 줄의 바탕이 나가지 않게). 기본 초점 테두리는 바깥으로 2px 떨어져 있어 카드 가장자리에서 잘린다. 그래서 줄과 칸에는 `focus-visible:-outline-offset-2`를 주어 테두리를 안쪽에 그린다.

### 2.5 지수 띠의 선

칸마다 오른쪽과 아래에 선을 긋고(`border-b border-r`), 목록 전체를 오른쪽과 아래로 1px 밀어(`-mb-px -mr-px`) 가장자리의 선을 카드 밖으로 내보낸다. 2×2에서도 1×4에서도 같은 클래스로 안쪽 선만 남는다. 칸의 수가 넷이 아니어도 어긋나지 않는다.

## 3. 바꾼 코드

### 3.1 지수 (`Home.jsx`)

전:

```jsx
<Card
  key={ticker}
  onClick={() => navigate(`/market/${encodeURIComponent(ticker)}`)}
  className={`flex cursor-pointer items-center justify-between gap-3 p-5 ${CARD_INTERACTIVE}`}
>
```

후:

```jsx
<li key={cell.ticker} className="min-w-0 border-b border-r border-border">
  <Link to={cell.href} className={`flex h-full min-w-0 flex-col gap-1 p-4 sm:p-5 ${ROW_HOVER}`}>
    <span className="truncate text-xs font-semibold text-text-muted">{cell.name}</span>
    {cell.priceText ? (...) : (<span className="truncate text-sm text-text-subtle">시세 없음</span>)}
    {cell.change && <Change change={cell.change} className="text-sm font-semibold" />}
  </Link>
</li>
```

| 줄 | 이유 |
|---|---|
| `Card onClick` → `Link` | 키보드로 닿는다. 새 탭으로 열 수 있다(설계 4.1절) |
| `h3` → `span` | 링크의 이름이 길어지지 않게(설계 4.5절) |
| `if (!data) return null`이 없다 | 시세가 없어도 칸이 남는다(설계 4.1절) |
| `formatPercent` → `Change`(`formatChangeBadge`) | 목록 화면과 같은 `▲ ▼` 글자(설계 4.2절) |

### 3.2 줄을 만드는 함수 (`homeRows.js`)

```js
const quoteOf = (prices, ticker, groupKey) => {
  const info = prices?.[ticker];
  if (!info || !(Number(info.price) > 0)) return { priceText: null, change: null };

  return {
    priceText: formatPrice(info.price, getUiCategory(groupKey, ticker)),
    change: ticker === "KRW=X" ? null : formatChangeBadge(info.change_pct),
  };
};
```

| 줄 | 이유 |
|---|---|
| `!(Number(info.price) > 0)` | 백엔드는 수집이 실패하면 `price: 0, change_pct: 0`을 넣는다. 0과 `0.00%`를 찍지 않는다(설계 4.2절) |
| `ticker === "KRW=X" ? null` | 환율은 등락을 보이지 않는다(2026-06-10의 결정. 주석째 옮겼다) |
| `info.change_pct` | 응답의 모든 항목에 이 이름으로 있다(설계 4.2절) |

```js
if (!asset && catalogStatus === "ready") {
  return { symbol, name: storedName, groupName: null, href: null, retired: true, priceText: null, change: null };
}
```

| 줄 | 이유 |
|---|---|
| `catalogStatus === "ready"` | 카탈로그 요청이 실패하면 `byTicker`가 비어 있다. 그때 모두를 "제공 종료"라고 하지 않는다(설계 7절의 첫 지적). `MyPage.jsx:557`과 같은 규칙 |
| `href: null` | 제공이 끝난 종목은 링크가 아니다 |

### 3.3 등락 (`Home.jsx`)

```jsx
function Change({ change, className = '' }) {
  const label = DIRECTION_LABEL[change.direction];
  return (
    <PriceChange direction={change.direction} className={className}>
      {label && <span className="sr-only">{label} </span>}
      {change.text}
    </PriceChange>
  );
}
```

`sr-only`는 화면에는 보이지 않고 화면 읽기 프로그램은 읽는 글자다. `▲`를 읽어 주지 않거나 "검은 삼각형"으로 읽는 프로그램에서도 "상승"이 들린다(설계 4.5절). `flat`에는 붙이지 않는다.

### 3.4 뉴스 (`Home.jsx`)

전: `<a href={item.link || '#'} target="_blank">`. 후: `item.link`가 있으면 `<a>`, 없으면 `<div>`. 카드 여덟 개가 카드 하나 안의 목록(`ul > li`)이 되었다.

### 3.5 색 (`index.css`, `tailwind.config.js`, `tokens.contrast.test.js`)

설계 4.3절의 다섯 자리다.

```css
--red-5: #fff1f1;
--blue-10: #ecf2fe;
--blue-95: #1a2a44;
--rise-soft: light-dark(var(--red-5), var(--red-95));
--fall-soft: light-dark(var(--blue-10), var(--blue-95));
```

`tailwind.config.js`의 `rise`, `fall`은 `{ DEFAULT, soft }` 묶음이 되었다(`accent`와 같은 모양). `text-rise`는 그대로 되고 `bg-rise-soft`가 생긴다.

## 4. 설계서와 다르게 한 것

| 설계서 | 실제 | 이유 |
|---|---|---|
| 가격 형식에 `favorite.categoryKey`를 쓰지 않는다(4.2절) | 카탈로그에 그 종목이 없을 때만 쓴다(`asset?.group ?? favorite.categoryKey`) | 카탈로그 요청이 실패한 경우 분야를 알 길이 이것뿐이다. 없으면 코인이 `$` 없이 찍힌다. 카탈로그에 있으면 설계서대로 `asset.group`만 쓴다. 테스트 둘이 지킨다 |
| `rise-soft`의 라이트 값으로 `red-10`이 있다(4.3절) | 새 원색 `red-5` | 2.2절 |
| 뉴스 줄에 "바깥 링크 표시"(4.1절) | 링크가 있는 줄에만 아이콘 | `link`가 없는 줄은 링크가 아니므로 표시할 것이 없다 |

설계서가 말하지 않은 것 가운데 달라진 동작이 하나 있다. 시세 요청이 실패했을 때 전에는 지수 카드가 하나도 보이지 않았다. 이제는 칸 넷이 "시세 없음"으로 보인다. "시세가 없어도 칸은 남긴다"(설계 4.1절)의 결과다. 오류를 알리는 문장은 여전히 없다(PR-6의 일).

## 5. 검증

| 명령 | 결과 |
|---|---|
| `npm run lint` | 오류 없음 |
| `npm test` | 230개 통과. 파일 넷: 대비 151, 색 이름 41, 서식 22, 홈 줄 16 |
| `npm run build` | 성공. CSS 91.05 kB, JS 519.39 kB |

코드를 바꾼 커밋 셋(`c3b768f`, `6a400f8`, `9d6f69a`)마다 셋을 돌렸고 모두 통과했다. 기준(`16bd0e3`)은 207개였다. 늘어난 23개: 대비 6(새 쌍 둘 × 두 모드, 대체 값 둘), 색 이름 1(새 파일 `homeRows.js`), 홈 줄 16.

**일부러 실패시킨 경우.**

| 바꾼 것 | 실패한 테스트 |
|---|---|
| `--red-5`를 `#f9d5d5`로 | `light: rise / rise-soft`. 3.95:1 |
| 대체 블록의 `--fall-soft`를 `--blue-10`으로 | `--fall-soft 은 다크 값과 같다` |
| `homeRows.js`의 조건 열 곳을 하나씩 | 열 번 모두 1~5개가 실패(표는 `docs/study/tests/homeRows.test.md`) |

**빌드한 CSS에서 본 것.** `.bg-rise-soft`, `.bg-fall-soft`, `.sr-only`, `.focus-visible\:-outline-offset-2:focus-visible{outline-offset:-2px}`, `.lg\:grid-cols-4`가 있다. 클래스 이름을 잘못 적으면 Tailwind가 조용히 빼기 때문에 확인했다.

**실제 앱에서 본 것 (2027-01-01, 주 세션).** `verify-ai-invest`의 일회용 인스턴스(SQLite, 데모 시세)를 띄우고 따로 쓴 Playwright 스크립트로 확인했다. 관심 종목은 로그인하지 않은 상태에서 `localStorage`의 `favoriteAssets`에 일곱 개를 심었다(`005930.KS`, `000660.KS`, `^KS11`, `KRW=X`, `BTC-USD`, `NVDA`, `XAU`).

| 성공 기준 (설계 6절) | 결과 |
|---|---|
| 2. 두 모드 × 폭 1280과 390, 관심 종목이 없는 경우와 있는 경우 | 여덟 장을 찍었다. 콘솔 오류 0건. 넷(라이트 1280 있음, 다크 390 있음, 라이트 390 없음, 초점)을 눈으로 보았다 |
| 3. 목적지와 Tab | 지수 칸 → `/market/%5EKS11`, 분야 칩 → `/category/kr_top10`, 관심 종목 줄 → `/detail/005930.KS`. Tab은 머리글, 지수 칸 넷, 칩 셋, 관심 종목 줄 다섯의 순서로 닿았다 |
| 4. `NVDA`, `XAU` | 둘 다 "제공 종료"이고 줄 안에 링크가 없다 |
| 5. 390에서 가로 넘침 | `scrollWidth - clientWidth`가 여덟 경우 모두 0 |
| 6. 다른 화면이 전과 같은가 | **비교하지 않았다.** 더한 것은 역할 둘과 클래스 둘뿐이고 다른 화면은 그 클래스를 쓰지 않는다는 것이 근거다 |

- 옅은 알약은 흰 카드 위에서 보인다. 초점 테두리는 첫 줄에서 카드 안쪽에 온전히 보였다.
- 링크의 접근성 이름은 띄어 읽힌다: `SK Hynix 한국 주식 48,117.62 하락 ▼ 0.37%`.
- 데모 뉴스에는 `link`가 없어 뉴스 줄이 모두 링크가 아닌 줄이었다. 링크가 있는 뉴스 줄은 실제 앱에서 보지 못했다.
- 로그인한 사람의 서버 동기화와 `isSyncing` 자리는 보지 못했다.
- 화면 읽기 프로그램으로 듣지 않았다.

**구현 뒤의 독립 리뷰 (2027-01-01).** 판정은 "고친 뒤 승인"이었다. 본 코드에서 막는 버그는 나오지 않았다. 고친 것:

| 지적 | 고친 것 |
|---|---|
| 검증 스킬 문서의 `role=link[name="SK Hynix"]`는 이름 전체와 맞아야 해서 0건이다. `text="제공 종료"`는 둘이라 `expect`가 실패한다 | 실제 앱에서 0건과 2건을 확인했다. `a:has-text("SK Hynix")`, `li:has-text("NVIDIA") >> text="제공 종료"`, `li:has-text("제공 종료") >> a`(없어야 한다)로 바꾸고 각각 1, 1, 0건을 확인했다. 검증 스킬의 `browse` 명령으로 돌린 것은 아니다(Windows에서 돌지 않는다) |
| 카탈로그가 `failed`면 빈 띠(테두리만 있는 카드)가 보인다 | 칸이 있을 때만 띠를 그린다 |
| 이름 없는 `div`의 `aria-busy`는 아무것도 전하지 않는다 | `role="status"`와 `sr-only` 문장 |
| 등락 값이 없으면 `0.00%`가 찍힌다 | `change_pct`가 `null`이나 `undefined`면 등락을 보이지 않는다 |
| 같은 기호가 둘이면 React key가 겹친다. `constructor` 같은 기호가 카탈로그에 있는 것으로 판정된다 | 기호로 한 번 걸러 내고 `Object.hasOwn`으로 찾는다 |
| 빠진 테스트(숫자 글자 가격, 음수 가격) | 더했다 |

고친 뒤: `npm run lint` 오류 없음, `npm test` 236개 통과(홈 줄 22), `npm run build` 성공. 실제 앱의 위 표를 다시 돌려 같은 결과를 보았다. 남긴 지적: `USD/KRW` 주석(결정의 날짜라 남겼다), 홈에 `h1`이 없는 것과 새 탭 안내(전부터 그랬다).

## 6. 배운 개념

- **`sr-only`.** 크기를 1px로 줄이고 잘라 내 화면에는 없지만 접근성 트리에는 남는 글자다. 기호(`▲`)처럼 읽는 방식이 프로그램마다 다른 것 옆에 둔다.
- **대비의 천장.** 글자색이 정해지면 가장 밝은 바탕(흰색)에서의 대비가 최댓값이다. 옅은 바탕은 그보다 낮을 수밖에 없다. 바탕을 고르기 전에 천장을 먼저 잰다.
- **음수 여백으로 바깥 선 지우기.** 모든 칸에 같은 선을 긋고 묶음을 1px 밀면 "첫째 칸은 빼고" 같은 조건이 필요 없다.
- **`overflow-hidden`과 초점 테두리.** 잘라 내는 상자 안에서는 바깥으로 그리는 테두리가 보이지 않는다. 안쪽으로 그린다.

## 7. 남긴 것

| 남긴 것 | 넘긴 곳 |
|---|---|
| 다른 화면의 전후 스크린샷 비교, 링크가 있는 뉴스 줄, 로그인한 사람의 동기화 자리 | 보지 못했다(5절). 정해진 PR 없음 |
| `formatPercent`를 부르는 화면이 없어졌다(`formatters.js:34`) | 지우지 않았다. 정해진 PR 없음 |
| 같은 지수가 띠에서는 `/market/`, 관심 종목에서는 `/detail/`로 간다 | 설계 4.2절 "알고 둔다". 정해진 PR 없음 |
| 로딩·오류 상태, 390에서 챗봇 단추가 겹치는 문제 | PR-6 (설계 5절) |
| 차트와 추세선, "리포트 있음" 표시, 기준 시각 | 설계 5절 |
| 홈에서 별을 눌러 빼는 동작 | 하지 않는다(설계 5절) |
| 새 탭으로 열리는 뉴스 링크에 "새 창" 안내가 없다 | 전부터 그랬다. 정해진 PR 없음 |
