# `frontend/src/utils/formatters.js`

## 한 줄 요약

가격, 등락, 시가총액, 종목 코드를 화면에 찍을 글자로 바꾸고 등락의 방향(`rise`, `fall`, `flat`)을 정한다. 이 모듈이 없으면 화면마다 숫자의 모양과 오름·내림의 기준을 따로 적게 된다. 실제로 홈이 기준을 따로 적어서 0을 오름으로 칠했다.

이 문서는 2027-01-01의 PR(`pr-fix/home-zero-change`)에서 처음 썼다. 그 PR이 고친 `changeDirection`과 `formatChangeBadge`를 자세히 적고, 나머지 함수는 하는 일만 적는다.

## 생긴 계기

- 파일은 2026-03-19의 커밋 `a792f83`부터 있다(`git log -- frontend/src/utils/formatters.js`). 처음 만든 이유를 적은 기록은 찾지 못했다.
- `changeDirection`이 생긴 계기: 홈의 0% 버그. 기록은 `docs/harness/records/project/home-zero-change-fix-2027-01-01.md`.

## 구성 요소

### 1. `changeDirection(value)` (`:43-47`)

```js
export const changeDirection = (value) => {
  if (value > 0) return "rise";
  if (value < 0) return "fall";
  return "flat";
};
```

**무엇을 하나.** 등락 값을 받아 방향 이름을 돌려준다. 색은 모른다. 색은 `PriceChange`가 방향 이름으로 정한다(`components/ui/PriceChange.jsx`).

**왜 이렇게 썼나.**

- 0은 오름도 내림도 아니다. 그래서 `>`와 `<`를 쓰고 나머지를 `flat`으로 보낸다.
- 나머지에는 0만 있는 것이 아니다. `null`, `undefined`, `NaN`, `"abc"`도 온다. 이 값들은 `> 0`도 `< 0`도 거짓이다. 모르는 값을 빨강이나 파랑으로 칠하지 않는다.
- `"1.5"` 같은 숫자 글자는 `>`가 숫자로 바꿔 비교한다. 그래서 `Number()`를 따로 부르지 않는다.

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| `value >= 0 ? "rise" : "fall"` (홈의 옛 조건) | 0이 오름이 된다. `null`은 오름, `undefined`는 내림이 된다 |
| `Number(value)`로 먼저 바꾼다 | 넣어도 빼도 테스트 22개의 결과가 같았다. 없는 쪽이 짧다 |
| `Math.sign`으로 -1, 0, 1을 돌려준다 | 부르는 쪽이 다시 이름으로 바꿔야 한다. `PriceChange`는 이름을 받는다 |

**함정.**

- `[1] > 0`은 참이다. 배열도 숫자로 바뀌기 때문이다. 백엔드는 숫자를 보내므로 막지 않았다.
- 아주 작은 값(`0.001`)도 오름이다. 화면의 글자는 두 자리로 반올림해 `+0.00%`나 `▲ 0.00%`로 찍힌다. 색과 글자가 어긋나 보일 수 있다.

### 2. `formatChangeBadge(value)` (`:49-56`)

```js
export const formatChangeBadge = (value) => {
  const num = Number(value ?? 0);
  const absText = `${Math.abs(num).toFixed(2)}%`;
  const direction = changeDirection(num);
  if (direction === "rise") return { text: `▲ ${absText}`, direction };
  if (direction === "fall") return { text: `▼ ${absText}`, direction };
  return { text: `0.00%`, direction };
};
```

**무엇을 하나.** 등락 값을 받아 글자(`▲ 0.84%`, `▼ 0.42%`, `0.00%`)와 방향을 함께 돌려준다.

**왜 이렇게 썼나.**

- 방향은 `changeDirection`에 묻는다. 규칙이 한 곳에 있어야 홈과 목록이 같은 값을 같은 색으로 칠한다.
- `▲`, `▼`를 붙인다. 색만으로 오름과 내림을 알리지 않기 위해서다(방향 계획서 4.5절, WCAG 1.4.1).
- `value ?? 0`: 값이 없으면 0으로 본다. `Number(undefined)`는 `NaN`이라 이 줄이 없으면 글자가 `NaN%`가 될 뻔하지만, 마지막 줄이 `0.00%`를 고정해 찍으므로 글자는 같다. 이 줄은 전부터 있었고 건드리지 않았다.

**함정.**

- 숫자가 아닌 글자(`"abc"`)를 넣으면 방향은 `flat`이고 글자는 `0.00%`다. 잘못된 값이 0처럼 보인다.
- `0.001`을 넣으면 `▲ 0.00%`가 된다.

### 3. 나머지 함수

| 함수 | 하는 일 |
|---|---|
| `formatPrice(value, category)` | 분야에 맞춰 가격을 찍는다. 채권은 `3.250%`, 원자재와 코인은 `$`, 환율은 `₩`, 그 밖은 쉼표와 소수 두 자리 |
| `formatPercent(value)` | `+0.84%`, `-0.42%`, `0.00%`. 값이 없으면 빈 글자 |
| `formatMarketCap(value, category)` | 시가총액. 한국 주식은 조·억, 그 밖은 T·B·M. 0이나 없는 값은 `-` |
| `formatTicker(ticker)` | `.KS`, `.KQ`를 뗀다 |

## 쓰는 곳

| 함수 | 부르는 곳 |
|---|---|
| `changeDirection` | 같은 파일의 `formatChangeBadge` |
| `formatChangeBadge` | `pages/CategoryView.jsx`, `pages/AssetDetail.jsx`, `pages/MarketSnapshot.jsx`, `utils/homeRows.js`(홈) |
| `formatPercent` | 없다 |

(2027-01-01, D3 홈의 커밋 `9d6f69a` 뒤에 `grep`으로 확인. 그 전에는 `pages/Home.jsx`가 `changeDirection`과 `formatPercent`를 불렀다.)

## 바뀐 역사

| 커밋 | 바뀐 것 |
|---|---|
| `a792f83` (2026-03-19) | 파일이 생겼다 |
| `8e7550e` (2026-12-30) | `formatChangeBadge`가 색 클래스(`className`) 대신 방향(`direction`)을 돌려준다 |
| `0738ab5` (2027-01-01) | `changeDirection`을 더했다. `formatChangeBadge`가 그것을 부른다 |
| `9d6f69a` (2027-01-01) | 파일은 그대로다. 홈이 `homeRows.js`를 거쳐 `formatChangeBadge`를 쓰게 되어 `formatPercent`를 부르는 곳이 없어졌다 |

## 알려진 한계

- `formatPercent`는 부르는 곳이 없는 채로 남아 있다. D3 홈 전에는 홈만 `+`, `-`를 써서 같은 값의 글자가 화면마다 달랐다.
- 반올림해 `0.00%`가 되는 작은 값도 오름이나 내림으로 칠한다.
- `formatPrice`와 `formatMarketCap`에는 테스트가 없다.

## 고칠 때 볼 것

- 방향의 기준을 바꾸면 `formatters.test.js`와 이 문서를 함께 고친다. 방향 이름 셋(`rise`, `fall`, `flat`)은 `PriceChange.jsx`의 `DIRECTION_CLASS`의 열쇠와 같아야 한다. 다른 이름을 돌려주면 `PriceChange`가 `flat`으로 그린다.
- `formatChangeBadge` 안에 조건을 다시 적지 않는다. 테스트는 두 함수의 결과가 같은지만 보므로 다시 적어도 떨어지지 않는다.
- 화면에서 `value >= 0` 같은 조건으로 방향을 직접 정하지 않는다.

## 검수할 때 볼 것

- 0, 값 없음, 숫자가 아닌 값이 각각 어디로 가는가?
- 같은 규칙이 다른 화면에 따로 적혀 있지 않은가? (`grep -rn ">= 0" frontend/src`)
- 색과 글자가 같은 값에서 나오는가?

## 스스로 답해 볼 질문

1. `null >= 0`과 `undefined >= 0`의 결과가 왜 다른가?
2. `changeDirection(-0)`은 무엇을 돌려주나? 왜인가?
3. 등락 `0.004`는 어떤 색과 어떤 글자로 보이나? 맞추려면 어디를 고쳐야 하나?
