# `frontend/src/utils/homeRows.js`

## 한 줄 요약

홈의 지수 칸과 관심 종목 줄에 무엇을 찍을지 정해서 돌려준다. 화면(`Home.jsx`)은 받은 것을 그리기만 한다. 이 모듈이 없으면 "시세가 있나", "제공이 끝났나", "등락을 보이나" 같은 판단이 화면 안에 있게 되고 테스트가 닿지 않는다.

## 생긴 계기

- 설계서 `docs/harness/records/project/design-d3-home-plan-2027-01-01.md` 4.2절. 독립 검토(7절)가 "시세가 있다"의 기준과 카탈로그 요청이 실패한 경우를 지적했다.
- 기록 `docs/harness/records/project/design-d3-home-2027-01-01.md`.

## 구성 요소

### 1. `quoteOf(prices, ticker, groupKey)` (`:4-13`)

```js
const quoteOf = (prices, ticker, groupKey) => {
  const info = prices?.[ticker];
  if (!info || !(Number(info.price) > 0)) return { priceText: null, change: null };

  return {
    priceText: formatPrice(info.price, getUiCategory(groupKey, ticker)),
    // USD/KRW(환율)은 전일 대비 등락을 표시하지 않는다(2026-06-10).
    change: ticker === "KRW=X" ? null : formatChangeBadge(info.change_pct),
  };
};
```

**무엇을 하나.** 종목 하나의 가격 글자와 등락을 만든다. 밖으로 내보내지 않는다. 두 함수가 함께 쓴다.

**왜 이렇게 썼나.**

- **시세가 있다 = 항목이 있고 `price`가 0보다 크다.** 백엔드는 수집이 실패하고 직전 값도 없으면 `price: 0, change_pct: 0`을 넣는다(설계 4.2절이 가리키는 `market_service.py:210-218`). 그대로 찍으면 `0.00`과 `0.00%`가 진짜 값처럼 보인다.
- `!(x > 0)`이라고 쓴 까닭: `x <= 0`과 다르다. `price`가 `undefined`나 `"abc"`면 `x <= 0`은 거짓이라 통과해 버린다. `!(x > 0)`은 "0보다 크다고 확인되지 않으면 없다"이다.
- 가격의 형식은 `getUiCategory(묶음, 종목 코드)`로 구한다. 채권은 `3.250%`, 환율은 `₩`, 코인은 `$`다(`formatters.js`의 `formatPrice`).
- `KRW=X`는 등락을 내지 않는다. 주석의 결정(2026-06-10)은 옛 `Home.jsx`와 `CategoryView.jsx:65`에 있던 것이다.
- 등락은 `formatChangeBadge`가 만든다. 목록 화면과 같은 함수라 0은 `flat`이다.
- `change_pct`를 읽는다. 응답의 모든 항목에 이 이름으로 있다(설계 4.2절).

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| 숫자만 돌려주고 화면이 서식을 입힌다 | 화면에 분야를 고르는 판단이 남는다. 테스트가 "채권은 %"를 볼 수 없다 |
| `price`가 0이어도 찍는다 | 위 |

**함정.** 정말로 값이 0인 자산이 생기면 "시세 없음"으로 보인다. 지금 목록에는 그런 자산이 없다(추정. 금리도 0보다 크다).

### 2. `buildIndexCells({ assets, prices })` (`:15-24`)

**무엇을 하나.** 카탈로그의 자산 가운데 `home` 번호가 있는 것을 번호 순서로 골라 칸을 만든다. 칸은 `{ ticker, name, href, priceText, change }`다.

**왜 이렇게 썼나.**

- 시세가 없어도 칸을 빼지 않는다. 옛 홈은 `if (!data) return null`로 카드를 뺐다. 띠에서는 칸이 빠지면 선이 어긋난다(설계 4.1절).
- `filter` 다음에 `sort`다. `sort`는 배열을 제자리에서 바꾸는데, `filter`가 새 배열을 만들어 주므로 저장소의 `assets`는 바뀌지 않는다. 테스트 하나가 이것을 본다.
- 이름은 `asset.name`이다(`displayName`이 아니다). 옛 홈과 같다. 이유는 `store-catalogStore.md`의 "왜 첫 화면 카드의 제목은 `name`인가".
- 주소는 `/market/<기호>`이고 `encodeURIComponent`로 감싼다. `^KS11`은 `%5EKS11`이 된다.

### 3. `buildFavoriteRows({ favorites, byTicker, groups, prices, catalogStatus })` (`:26-46`)

**무엇을 하나.** 저장된 관심 종목마다 줄 하나를 만든다. 줄은 `{ symbol, name, groupName, href, retired, priceText, change }`다.

| 경우 | `name` | `groupName` | `href` | `retired` | 가격과 등락 |
|---|---|---|---|---|---|
| 카탈로그에 있고 시세가 있다 | 카탈로그의 `displayName` | `menu ?? label` | `/detail/…` | `false` | 있다 |
| 카탈로그에 있고 시세가 없다 | 같다 | 같다 | `/detail/…` | `false` | `null` |
| 카탈로그가 `ready`인데 거기 없다 | 저장된 이름 | `null` | `null` | `true` | `null` |
| 카탈로그가 `ready`가 아니고 거기 없다 | 저장된 이름 | `null` | `/detail/…` | `false` | 시세가 있으면 있다 |

**왜 이렇게 썼나.**

- **`catalogStatus === "ready"`일 때만 "제공 종료".** 카탈로그 요청이 실패하면 `byTicker`가 빈 채로 남는다(`catalogStore.js:25-28`). 상태를 보지 않으면 모든 관심 종목이 제공 종료로 보인다. `MyPage.jsx:557`이 같은 규칙을 쓴다.
- 분야 이름은 묶음의 `menu`, 없으면 `label`이다. `macro` 묶음은 `menu`가 없다.
- 가격의 형식은 `asset?.group ?? favorite.categoryKey`로 정한다. 카탈로그에 있으면 카탈로그의 묶음만 본다. 저장된 `categoryKey`는 `null`일 수 있고 틀릴 수도 있다. 카탈로그에 없을 때(요청 실패)만 저장된 값을 쓴다. 설계서는 "쓰지 않는다"고 적었고, 이 대체는 구현에서 더했다(기록 4절).
- 저장된 이름이 비었으면 종목 코드(`formatTicker`)를 쓴다.
- 줄의 순서는 저장된 순서 그대로다. 저장소는 새로 더한 것을 앞에 둔다(`favoriteStore.js`의 `toggleFavorite`).

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| 제공이 끝난 줄을 빼 버린다 | 사용자가 모은 것이 말없이 사라진다. 내 정보 화면도 남겨 보인다 |
| `retired` 대신 `status: "ok" \| "no-price" \| "retired"` | 화면이 필요한 것은 `href`가 있나, `priceText`가 있나, `retired`인가다. 이름을 하나 더 만들 필요가 없었다 |

**함정.**

- 제공이 끝난 종목은 시세 응답에 값이 있어도 가격을 내지 않는다. 테스트가 본다.
- 같은 `symbol`이 두 번 저장되어 있으면 줄도 둘이고 화면의 `key`가 겹친다. 저장소가 더할 때 같은 것을 걸러 내므로 지금은 생기지 않는다.

## 쓰는 곳

`pages/Home.jsx:99-106`. 다른 곳은 없다.

## 바뀐 역사

- `6a400f8` (2027-01-01): 새로 만들었다.
- `9d6f69a` (2027-01-01): `Home.jsx`가 쓰기 시작했다.

## 알려진 한계

- 묶음을 찾을 때마다 `groups.find`를 돈다. 묶음이 다섯, 관심 종목이 수십 개라 문제가 되지 않는다(재지 않았다. 추정).
- 카탈로그 요청이 실패했고 저장된 `categoryKey`도 없으면 가격이 기본 형식(쉼표와 소수 두 자리)으로 찍힌다. 코인의 `$`나 채권의 `%`가 없다.
- 제공 종료와 숨김(`listed = false`)을 가리지 않는다. 숨긴 자산도 "제공 종료"다.

## 고칠 때 볼 것

- 줄의 모양(열쇠 이름)을 바꾸면 `Home.jsx`의 `FavoriteRow`와 테스트의 `toEqual` 둘을 함께 고친다.
- "제공 종료"의 규칙을 바꾸면 `MyPage.jsx:557`, `CategoryView.jsx`의 옆 목록, 검증 스킬 문서 `not-provided.md`를 함께 본다.
- `KRW=X` 줄의 주석을 지우지 않는다. 왜 환율만 등락이 없는지 적은 곳이 여기와 `CategoryView.jsx`뿐이다.
- 시세 응답의 열쇠(`price`, `change_pct`)가 바뀌면 여기가 조용히 "시세 없음"을 낸다. 백엔드의 `market_service.py`와 함께 본다.

## 검수할 때 볼 것

- 값이 없을 때와 0일 때를 따로 다루는가?
- "목록에 없다"와 "목록을 받지 못했다"를 가리는가?
- 함수가 받은 배열을 바꾸지 않는가?

## 스스로 답해 볼 질문

1. `!(Number(info.price) > 0)`을 `Number(info.price) <= 0`으로 바꾸면 어떤 입력에서 결과가 달라지나?
2. 카탈로그 요청이 실패한 날, 관심 종목 `NVDA`(이미 제공이 끝남)는 홈에서 어떻게 보이나? 누르면 어디로 가나?
3. `buildIndexCells`에서 `filter`와 `sort`의 순서를 바꾸면 무엇이 달라지나?
