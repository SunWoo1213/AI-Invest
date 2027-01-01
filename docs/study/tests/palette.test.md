# `frontend/src/palette.test.js`

돌리는 명령은 `cd frontend && npm test`다. PR-2의 커밋 `1a32e9d`(2026-12-30)에서 처음 생겼다. 화면을 옮긴 커밋 `8e7550e` 바로 다음이다. 색 역할의 설명은 `docs/study/code/frontend-tokens.md`.

## 이 파일이 지키는 것

화면 코드(`frontend/src`의 `.js`, `.jsx`)가 색을 역할 이름(`bg-surface`, `text-rise`)으로만 쓴다. `bg-slate-800` 같은 Tailwind의 색 이름, `text-white` 같은 검정과 흰색, `#334155` 같은 색 값을 직접 적으면 떨어진다.

지키는 이유: 직접 적은 색은 모드가 바뀌어도 그대로다. 화면을 모두 옮긴 뒤에 누가 한 줄을 다시 직접 적으면 그 자리만 라이트 모드에서 짙게 남는다. 방향 계획서 `design-refresh-plan-2026-12-29.md` 4.7절의 표가 이 검사를 "옮긴 뒤에 다시 색을 직접 적는 것"을 잡는 장치로 적는다.

## 준비하는 코드

### 찾는 무늬 셋 (`:10-14`)

```js
const PALETTE =
  /\b(?:slate|gray|zinc|...|pink|rose)-(?:50|[1-9]00|950)\b/;
const BLACK_WHITE =
  /\b(?:bg|text|border|ring|from|to|via|fill|stroke|shadow|placeholder|divide|outline|decoration)-(?:black|white)\b/;
const HEX = /#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/;
```

- `PALETTE`: Tailwind의 색 이름 22개 뒤에 단계(50, 100~900, 950)가 붙은 글자. `slate-800`, `emerald-400`.
- `BLACK_WHITE`: 색을 받는 접두어 뒤의 `black`, `white`. `bg-white`, `text-black`.
- `HEX`: `#` 뒤의 여섯 자리나 세 자리 16진수.
- `\b`는 낱말의 경계다. `(?:...)`는 묶기만 하고 따로 꺼내지 않는 괄호다.

**왜 이렇게 골랐나.** `PALETTE`는 접두어(`bg-`, `text-`)를 보지 않는다. `hover:border-emerald-300`, `shadow-red-950/20`, `from-emerald-400`처럼 앞에 무엇이 붙든 잡는다. `BLACK_WHITE`는 접두어를 본다. `black`, `white`는 보통 낱말이기도 해서 접두어 없이 잡으면 색이 아닌 글자까지 걸린다.

### 검사할 파일을 모은다 (`:6-25`)

```js
const NOT_MIGRATED = ["pages/NotificationsSettings.jsx", "components/ProtectedRoute.jsx"];

const sourceFiles = (dir) =>
  readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(path);
    return /\.(js|jsx)$/.test(entry.name) && !/\.test\.js$/.test(entry.name) ? [path] : [];
  });
```

- `sourceFiles`는 자기 자신을 다시 부르는 함수(재귀)다. 폴더를 만나면 그 안으로 들어가고, 파일이면 `.js`나 `.jsx`인 것만 모은다. 테스트 파일(`.test.js`)은 뺀다. 테스트 자신이 색 이름을 글자로 갖고 있기 때문이다.
- `flatMap`은 `map`한 뒤 한 겹 편다. 폴더마다 나온 배열을 한 배열로 잇는다.
- `.replaceAll("\\", "/")`는 Windows의 경로 구분자를 `/`로 바꾼다. 테스트 이름과 `NOT_MIGRATED`의 비교가 운영체제와 상관없이 같게 된다.

**`NOT_MIGRATED`는 왜 있나.** 두 파일은 어느 화면에서도 쓰이지 않는 죽은 파일이다(계획 4.9절). 삭제는 승인이 필요한 일이라 이 PR에서 지우지 않았고, 옮기지도 않았다. 그래서 이름으로 뺐다. 지우는 PR에서 이 두 줄도 함께 지운다.

## 테스트마다

### `검사할 파일을 찾는다` (`:28-30`)

```js
expect(files.length).toBeGreaterThan(20);
```

- **왜 있나.** 경로를 잘못 잡아 파일을 하나도 찾지 못하면 아래의 `it.each`가 돌 것이 없어 "통과"로 끝난다. 그 조용한 통과를 막는다.
- **입력을 왜 그렇게 골랐나.** 지금 검사하는 파일은 39개다(`find frontend/src -name "*.js" -o -name "*.jsx"`에서 테스트 파일을 빼면 41개, 거기서 `NOT_MIGRATED` 둘을 뺀 수). 20은 "폴더를 통째로 놓치면 떨어지고, 파일 몇 개를 지워도 떨어지지 않는" 수로 잡은 것으로 추정한다.

### 파일마다 하나 (`:32-38`)

```js
it.each(files)("%s", (path) => {
  const offending = readFileSync(join(SRC, path), "utf8")
    .split("\n")
    .map((line, index) => ({ line: index + 1, text: line.trim() }))
    .filter(({ text }) => PALETTE.test(text) || BLACK_WHITE.test(text) || HEX.test(text));
  expect(offending).toEqual([]);
});
```

- **왜 있나.** 위 "지키는 것".
- **무엇을 확인하나.** 파일을 줄로 나누어 무늬 셋 가운데 하나라도 맞는 줄을 모은다. 그 목록이 비어 있어야 한다.
- **왜 `toEqual([])`인가.** `expect(offending.length).toBe(0)`이면 실패했을 때 "1은 0이 아니다"만 보인다. 목록째 비교하면 줄 번호와 그 줄의 글자가 보인다.
- **왜 파일마다 테스트 하나인가.** 실패했을 때 테스트 이름이 곧 파일 경로다. 그래서 `npm test`의 개수가 파일 수를 따라 바뀐다. PR-2 때는 40이었다(파일 39개와 위의 테스트 하나). D3 홈(2027-01-01)에서 `utils/homeRows.js`가 늘어 41이다.

## 망가뜨려 본 결과

- 일부러 꾸민 것이 아니라 실제로 한 번 떨어졌다. `store/themeStore.js`에 새로 쓴 줄이 `CSS.supports("color", "light-dark(#000, #fff)")`였다. `HEX`의 세 자리 무늬가 `#000`을 잡았다. `light-dark(black, white)`로 고쳤다(`themeStore.js:70`). 화면에 그려지는 색이 아닌 글자도 잡는다는 것을 이때 알았다.
- `PALETTE`와 `BLACK_WHITE`를 일부러 떨어뜨려 본 기록은 없다. 화면을 옮기는 동안 이 테스트가 줄을 잡았는지도 기록에 없다(테스트는 옮긴 뒤 독립 검토의 지적으로 더했다).

## 배운 것

- "모두 옮겼다"는 한 번의 사실이다. 테스트가 없으면 다음 PR에서 깨진다. 옮기기가 끝난 PR에서 막는 장치를 함께 넣는다.
- 글자를 찾는 검사는 뜻을 모른다. `#000`이 색으로 쓰였는지 CSS 기능을 묻는 글자인지 가리지 않는다. 그런 줄은 검사를 피해 가게 고쳐 쓴다(`black`, `white`).
- 빼는 목록(`NOT_MIGRATED`)은 짧게, 이름으로 적는다. 폴더째 빼면 그 폴더의 새 파일이 검사를 받지 않는다.

## 빈틈과 다음에 할 일

- `.css` 파일은 읽지 않는다. `index.css`는 색 값을 적는 곳이라 읽을 수 없다. 쓰이지 않는 `App.css`도 그래서 검사 밖이다.
- `index.html`은 읽지 않는다.
- `rgb(...)`, `hsl(...)`로 적은 색은 잡지 못한다. `bg-[rgb(0,0,0)]`이나 `style={{ color: "rgb(0 0 0)" }}`가 그렇다.
- `style={{ color: "red" }}`처럼 접두어 없이 적은 색 이름은 잡지 못한다.
- 바탕 층 변수를 직접 읽는 것(`var(--gray-88)`)은 잡지 못한다. 화면 코드는 역할 변수만 써야 한다(계획 4.2절).
- 주석 속의 글자도 잡는다. `// slate-800에서 옮김` 같은 주석을 쓰면 떨어진다.
- `#` 뒤에 16진수처럼 보이는 세 글자나 여섯 글자가 오는 다른 글자(예: 주소의 `#abc`)도 잡는다. 지금 그런 줄은 없다(테스트가 통과한다).
- 죽은 파일 둘은 검사 밖이다. 누가 그 파일을 다시 화면에 이으면 옮기지 않은 색이 그대로 나온다.
- 다음에 할 일(정해진 PR은 없다): 죽은 파일을 지우는 PR에서 `NOT_MIGRATED`를 비운다. `PALETTE`와 `BLACK_WHITE`를 일부러 떨어뜨려 보고 결과를 이 문서에 적는다.
