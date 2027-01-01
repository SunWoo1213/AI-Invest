# `frontend/src/utils/formatters.test.js`

돌리는 명령은 `cd frontend && npm test`다. 2027-01-01의 커밋 `0738ab5`(`pr-fix/home-zero-change`)에서 처음 생겼다. 코드의 설명은 `docs/study/code/utils-formatters.md`.

## 이 파일이 지키는 것

등락이 0이거나 값이 없을 때 방향이 `flat`이다. 오름이나 내림으로 칠하지 않는다. 그리고 `formatChangeBadge`의 방향이 `changeDirection`의 결과와 같다.

지키는 이유: 홈이 `change_pct >= 0`으로 방향을 정해서 0을 오름 색으로 칠했다(`home-zero-change-fix-2027-01-01.md` 1절).

## 테스트마다

### `changeDirection`: 오름과 내림 (`:6-15`)

```js
it.each([
  [0.84, "rise"],
  [0.001, "rise"],
  ["1.5", "rise"],
  [-0.42, "fall"],
  [-0.001, "fall"],
  ["-1.5", "fall"],
])("%s 은 %s", (value, expected) => {
  expect(changeDirection(value)).toBe(expected);
});
```

- **왜 있나.** 0을 고치다가 오름과 내림을 망가뜨리는 것을 막는다.
- **입력을 왜 그렇게 골랐나.** `0.001`과 `-0.001`은 0 바로 옆이다. 조건을 `> 1`처럼 잘못 잡으면 여기서 떨어진다. `"1.5"`는 숫자가 글자로 올 때다.

### `changeDirection`: 등락이 0 (`:17-19`)

```js
it.each([[0], [-0], ["0"], ["0.00"]])("등락이 0(%s)이면 flat", (value) => {
  expect(changeDirection(value)).toBe("flat");
});
```

- **왜 있나.** 이 PR이 고친 버그 그 자체다.
- **입력을 왜 그렇게 골랐나.** `-0`은 자바스크립트에 따로 있는 값이다. `-0 < 0`은 거짓이라 `flat`이어야 한다. `"0.00"`은 글자로 온 0이다.

### `changeDirection`: 값이 없거나 숫자가 아님 (`:21-23`)

```js
it.each([[null], [undefined], [Number.NaN], ["abc"], [""], [{}]])("값이 없거나 숫자가 아니면(%s) flat", (value) => {
  expect(changeDirection(value)).toBe("flat");
});
```

- **왜 있나.** 옛 조건에서 `null`은 오름, 나머지 넷(`undefined`, `NaN`, `"abc"`, `{}`)은 내림, `""`은 오름이었다. 모르는 값에 색을 주지 않는다.
- **입력을 왜 그렇게 골랐나.** `null`과 `undefined`는 비교할 때 서로 다르게 바뀐다(0과 `NaN`). 둘을 다 넣어야 한다.

### `formatChangeBadge`: 방향이 같다 (`:27-29`)

```js
it.each([[0.84], [-0.42], [0], [null], [undefined]])("%s 의 방향은 changeDirection과 같다", (value) => {
  expect(formatChangeBadge(value).direction).toBe(changeDirection(value));
});
```

- **왜 있나.** 홈과 목록 화면이 같은 값에 다른 방향을 주던 것이 버그의 모양이었다. 두 함수가 갈리면 떨어진다.

### `formatChangeBadge`: 글자 (`:31-35`)

- **왜 있나.** `formatChangeBadge`를 `changeDirection`을 부르게 고쳤다. 글자(`▲ 0.84%`, `▼ 0.42%`, `0.00%`)가 그대로인지 본다.

## 망가뜨려 본 결과

모두 2027-01-01에 직접 돌렸다. 테스트는 22개다.

| 바꾼 것 | 실패 |
|---|---|
| 옛 동작 그대로(`value >= 0 ? "rise" : "fall"`) | 13개. 0의 넷, 값 없음의 여섯, 방향 비교의 셋 |
| `value > 0` → `value >= 0` | 8개 |
| `value < 0` → `value <= 0` | 8개 |
| 오름일 때 `"fall"`을 돌려줌 | 4개 |
| `Number(value)`를 넣음 | 0개. 동작이 같다 |
| `formatChangeBadge`가 `changeDirection`을 부르지 않고 같은 조건을 다시 적음 | 0개 (아래 빈틈) |

## 배운 것

- 화면 안의 조건은 테스트가 닿지 않는다. 함수로 빼면 닿는다.
- 옛 동작을 그대로 옮긴 함수에 먼저 테스트를 돌리면 버그가 숫자로 보인다. `null`과 `undefined`가 서로 다른 색이었다는 것도 그때 알았다.
- 넣어도 빼도 테스트가 같은 줄(`Number()`)은 없어도 되는 줄이다.

## 빈틈과 다음에 할 일

- `Home.jsx`가 `changeDirection`을 실제로 부르는지는 보지 않는다. 화면을 그리는 테스트 도구(jsdom 등)가 없다. 누가 홈에 `>= 0`을 다시 적어도 이 파일은 통과한다.
- "규칙이 한 곳에 있다"는 것은 지키지 못한다. 결과가 같은지만 본다.
- `formatPrice`, `formatPercent`, `formatMarketCap`, `formatTicker`의 테스트가 없다. 정해진 PR은 없다.
