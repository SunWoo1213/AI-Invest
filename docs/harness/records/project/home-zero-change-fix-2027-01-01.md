# 홈의 0% 버그 수정 학습 기록 (2027-01-01)

브랜치 `pr-fix/home-zero-change`. 기준은 `pr-design-d2/screens`(`117e49a`)이다. 코드 커밋은 `0738ab5` 하나다. 바뀐 파일은 셋이다: `frontend/src/utils/formatters.js`, `frontend/src/utils/formatters.test.js`(새 파일), `frontend/src/pages/Home.jsx`.

## 1. 문제

홈의 지수 카드는 등락이 0이면 오름 색(빨강)으로 칠했다.

```js
const isPositive = data.change_pct >= 0;
const direction = isPositive ? 'rise' : 'fall';
```

- `0 >= 0`은 참이다. 그래서 0이 `rise`가 된다.
- 홈에는 `flat`이 아예 없었다. 방향이 둘뿐이었다.
- 목록 화면(`CategoryView.jsx`)이 쓰는 `formatChangeBadge`는 같은 0을 `flat`으로 본다. 같은 값이 화면마다 다른 색이었다.

어떻게 알았나: D2의 기록이 "일부러 건드리지 않았다. 동작의 수정이라 따로 PR을 내고 실패하는 테스트를 먼저 쓴다"고 남겼다(`design-d2-screens-2026-12-30.md` 9절). 이번에 테스트로 확인했다(5절).

테스트를 쓰다가 더 알게 된 것: 값이 `null`이면 오름, `undefined`면 내림이었다. `null >= 0`은 참이고 `undefined >= 0`은 거짓이기 때문이다.

백엔드는 수집이 실패하고 직전 값도 없으면 `change_pct: 0`을 넣는다(`backend/app/services/market_service.py:210-218`, D3 설계서 4.2절의 인용). 이때 홈은 빨강이었다.

## 2. 선택지

| 선택지 | 판단 |
|---|---|
| **방향 계산을 `formatters.js`의 함수 하나로 빼고 `formatChangeBadge`도 그 함수를 부른다** | **골랐다** |
| `Home.jsx` 안에서 조건만 고친다(`> 0`, `< 0`, 그 밖) | 고르지 않았다. 화면 안의 조건은 테스트할 수 없다(이 저장소의 프론트 테스트는 순수 함수만 돌린다). 규칙도 두 곳에 남는다 |
| 홈이 `formatChangeBadge`를 그대로 쓴다 | 고르지 않았다. 글자가 `+0.84%`에서 `▲ 0.84%`로 바뀐다. 이 PR은 색만 고친다 |

## 3. 선택과 이유

`changeDirection(value)`를 더했다. 0보다 크면 `rise`, 작으면 `fall`, 그 밖은 `flat`이다.

전 (`Home.jsx`):

```js
const isPositive = data.change_pct >= 0;
const direction = isPositive ? 'rise' : 'fall';
```

후 (`Home.jsx`, `formatters.js`):

```js
const direction = changeDirection(data.change_pct);
```

```js
export const changeDirection = (value) => {
  if (value > 0) return "rise";
  if (value < 0) return "fall";
  return "flat";
};
```

| 줄 | 이유 |
|---|---|
| `value > 0`, `value < 0` | 0은 어느 쪽에도 들지 않는다 |
| 마지막 `return "flat"` | 0, `null`, `undefined`, `NaN`, 숫자가 아닌 글자가 모두 여기로 온다. 모르는 값을 오름이나 내림으로 칠하지 않는다 |
| `Number()`로 바꾸지 않는다 | `>`와 `<`가 글자를 숫자로 바꿔 비교한다(`"1.5" > 0`은 참, `"abc" > 0`은 거짓). `Number()`를 넣었다 빼도 테스트 22개의 결과가 같았다 |

`formatChangeBadge`는 자기 조건 대신 `changeDirection`을 부른다. 결과는 전과 같다.

```js
const direction = changeDirection(num);
if (direction === "rise") return { text: `▲ ${absText}`, direction };
if (direction === "fall") return { text: `▼ ${absText}`, direction };
return { text: `0.00%`, direction };
```

화면의 글자는 그대로다. 홈은 여전히 `formatPercent`를 쓰고 0은 `0.00%`로 보인다. 색만 회색(`flat`)이 된다.

## 4. 대가

- `formatters.js`에 함수가 하나 늘었다.
- 홈과 목록 화면의 글자는 여전히 다르다(`+0.84%`와 `▲ 0.84%`). 이 PR은 맞추지 않는다. D3의 홈 재설계가 홈을 `formatChangeBadge`로 옮긴다.
- 값이 없는 경우(`null`, `undefined`)의 색이 바뀐다. 전에는 빨강이나 파랑이었고 이제 회색이다. 글자는 `formatPercent`가 빈 글자를 내므로 보이지 않는다.

## 5. 검증

### 수정 전 실패

방향 계산을 옛 동작 그대로 함수로 옮기고(`(value) => (value >= 0 ? "rise" : "fall")`) 테스트를 돌렸다. `formatters.test.js` 22개 가운데 13개가 실패했다.

```text
 ❯ src/utils/formatters.test.js (22 tests | 13 failed) 8ms
   ❯ changeDirection (16)
     × 등락이 0(0)이면 flat 2ms
     × 등락이 0(-0)이면 flat 0ms
     × 등락이 0(0)이면 flat 0ms
     × 등락이 0(0.00)이면 flat 0ms
     × 값이 없거나 숫자가 아니면(null) flat 0ms
     × 값이 없거나 숫자가 아니면(undefined) flat 0ms
     × 값이 없거나 숫자가 아니면(NaN) flat 0ms
     × 값이 없거나 숫자가 아니면(abc) flat 0ms
     × 값이 없거나 숫자가 아니면() flat 0ms
     × 값이 없거나 숫자가 아니면({}) flat 0ms
   ❯ formatChangeBadge (6)
     × 0 의 방향은 changeDirection과 같다 0ms
     × null 의 방향은 changeDirection과 같다 0ms
     × undefined 의 방향은 changeDirection과 같다 0ms

 FAIL  src/utils/formatters.test.js > changeDirection > 등락이 0(0)이면 flat
AssertionError: expected 'rise' to be 'flat' // Object.is equality
Expected: "flat"
Received: "rise"

 FAIL  src/utils/formatters.test.js > changeDirection > 값이 없거나 숫자가 아니면(undefined) flat
AssertionError: expected 'fall' to be 'flat' // Object.is equality
Expected: "flat"
Received: "fall"

 Test Files  1 failed | 2 passed (3)
      Tests  13 failed | 194 passed (207)
```

### 수정 후 통과

```text
 Test Files  3 passed (3)
      Tests  207 passed (207)
```

| 명령 | 결과 |
|---|---|
| `npm run lint` | 오류 없음 |
| `npm test` | 207개 통과. 파일 셋: 대비 145, 색 이름 40, 서식 22 |
| `npm run build` | 성공. CSS 89.26 kB, JS 515.57 kB |

색 이름 검사의 개수가 그대로 40인 까닭: 그 검사는 테스트 파일을 빼고 센다. 이 PR은 화면 파일을 더하지 않았다.

### 일부러 틀리게 고쳐 본 것

| 바꾼 것 | 실패한 테스트 |
|---|---|
| `value > 0` → `value >= 0` | 8개 |
| `value < 0` → `value <= 0` | 8개 |
| `rise`와 `fall`을 바꿔 돌려줌(오름 쪽만) | 4개 |
| `Number(value)`를 넣거나 뺌 | 0개. 동작이 같아서다(3절) |
| `formatChangeBadge`가 `changeDirection`을 부르지 않고 같은 조건을 다시 적음 | 0개. 테스트는 결과가 같은지만 본다. "한 곳에 있다"는 코드를 읽어야 안다 |

### 하지 않은 확인

- 실제 앱에서 등락이 0인 카드의 색을 보지 않았다. 테스트는 함수만 본다. `Home.jsx`가 이 함수를 부른다는 것은 diff를 읽어 확인했다.
- 실제 시세에서 등락이 정확히 0인 경우가 얼마나 잦은지는 재지 않았다.

## 6. 배운 개념

- **경계값.** `>=`와 `>`의 차이는 0 하나에서만 드러난다. 테스트는 그 경계(0, `-0`, `"0"`)를 직접 넣어야 한다.
- **`null`과 `undefined`의 비교.** `null >= 0`은 참, `undefined >= 0`은 거짓이다. `null`은 비교할 때 0이 되고 `undefined`는 `NaN`이 된다. `NaN`이 낀 비교는 모두 거짓이다.
- **옮기고 나서 고친다.** 화면 안의 조건은 테스트가 닿지 않는다. 먼저 동작을 그대로 함수로 옮기면 "지금 틀렸다"를 테스트로 보일 수 있다.

## 7. 남긴 것

| 남긴 것 | 넘긴 곳 |
|---|---|
| 홈의 글자를 목록 화면과 같은 `▲ ▼`로 맞추기 | D3 홈 재설계(`pr-design-d3/home`) |
| `formatChangeBadge`에 숫자가 아닌 글자를 넣으면 `0.00%`로 보인다. `0.001`은 `▲ 0.00%`가 된다 | 정해진 PR 없음. 전부터 그랬다 |
| 상세와 스냅샷 화면의 `changePercent ?? change_pct ?? 0` | 건드리지 않았다. 둘 다 `formatChangeBadge`를 쓰므로 0은 이미 `flat`이다 |
