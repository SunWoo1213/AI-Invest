# `frontend/src/store/themeStore.js` 와 `index.html`의 첫 스크립트

## 한 줄 요약

사용자가 고른 화면 모드(시스템, 라이트, 다크)를 기억하고 `<html>`의 `data-theme` 속성으로 옮긴다. 이 모듈이 없으면 앱은 기기 설정만 따르고, 사용자가 모드를 고를 수 없다.

## 생긴 계기

- 방향 계획서 `docs/harness/records/project/design-refresh-plan-2026-12-29.md` 4.3절 2번(모드는 `data-theme`으로), 4번(선택 셋, `localStorage`, `<head>`의 스크립트).
- PR 기록: `docs/harness/records/project/design-d2-screens-2026-12-30.md` 3.1절, 5절.
- 색 변수 쪽의 설명: `docs/study/code/frontend-tokens.md`.

## 전체 흐름

```text
페이지를 연다
  → index.html의 <script>: 저장된 값이 light나 dark면 <html data-theme="...">
  → CSS: data-theme이 있으면 그 모드, 없으면 기기 설정 (index.css의 color-scheme)
  → React가 뜬다 → themeStore.js가 같은 값을 다시 읽어 상태로 둔다
사용자가 스위치를 누른다
  → setChoice: 저장 → data-theme 바꾸기 → 상태 바꾸기
```

색을 바꾸는 것은 CSS다. 이 모듈은 속성 하나를 붙이고 떼는 일만 한다.

## 구성 요소

### 1. `index.html`의 스크립트 (`frontend/index.html:9-18`)

```html
<script>
  try {
    var storedTheme = localStorage.getItem("theme");
    if (storedTheme === "light" || storedTheme === "dark") {
      document.documentElement.setAttribute("data-theme", storedTheme);
    }
  } catch (error) {
    document.documentElement.removeAttribute("data-theme");
  }
</script>
```

**무엇을 하나.** `localStorage`(브라우저가 사이트마다 두는 저장소)에서 `theme`을 읽는다. `light`나 `dark`면 `<html>`에 속성을 붙인다. `document.documentElement`가 `<html>`이다.

**왜 이렇게 썼나.** `<head>`의 스크립트는 화면이 그려지기 전에 돈다. React는 그 뒤에 뜬다. 이 스크립트가 없으면 라이트를 고른 사용자가 다크 기기에서 짙은 화면을 잠깐 본다(계획 4.3절 4번이 web.dev의 문장을 근거로 든다).

**버린 대안.** 스토어에서만 속성을 붙인다. 깜빡임이 생긴다(위).

**함정.**

- 이 스크립트와 스토어의 `readChoice`는 같은 규칙을 두 번 적는다. 열쇠 이름(`"theme"`)이나 받는 값을 바꾸면 둘 다 고친다.
- 배포 서버가 인라인 스크립트(HTML 안에 바로 적은 스크립트)를 막는 보안 머리(CSP)를 보내면 이 스크립트가 돌지 않는다. 그때는 깜빡임이 생기고, 스토어가 뜬 뒤에 모드가 맞춰진다. 서버가 그 머리를 보내는지는 확인하지 못했다(계획 4.3절 "확인하지 못한 것").

### 2. 읽기와 쓰기 (`themeStore.js:3-26`)

```js
const readChoice = () => {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored === "light" || stored === "dark" ? stored : "system";
  } catch {
    return "system";
  }
};
```

**무엇을 하나.** 저장된 값을 읽어 셋 가운데 하나로 돌려준다. 값이 없거나 다른 글자면 `"system"`이다.

```js
const storeChoice = (choice) => {
  try {
    if (choice === "system") {
      localStorage.removeItem(STORAGE_KEY);
    } else {
      localStorage.setItem(STORAGE_KEY, choice);
    }
    return true;
  } catch {
    return false;
  }
};
```

**왜 이렇게 썼나.**

- `"system"`은 저장하지 않고 지운다. "고른 것만 적는다"(계획 4.3절 4번). 저장된 값이 없다는 것이 곧 "시스템"이다. 그래서 `index.html`의 스크립트는 `"system"`이라는 글자를 몰라도 된다.
- `try`/`catch`: 브라우저 설정에 따라 `localStorage`를 읽거나 쓸 때 오류가 난다. 그때도 화면은 떠야 한다.

**함정.** `storeChoice`는 성공했는지를 돌려주지만 부르는 쪽(`:47`)이 그 값을 쓰지 않는다. 저장이 실패하면 모드는 이번 화면에서만 바뀌고 새로 고치면 돌아간다. 사용자에게 알리지 않는다.

### 3. 풀이와 적용 (`themeStore.js:28-39`)

```js
const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");

const resolveTheme = (choice) => {
  if (choice !== "system") return choice;
  return darkQuery.matches ? "dark" : "light";
};
```

**무엇을 하나.** `choice`(고른 것, 셋 가운데 하나)를 `resolved`(실제로 그려지는 모드, 둘 가운데 하나)로 바꾼다. `matchMedia`는 기기의 설정을 스크립트에서 읽는 브라우저 함수다. `.matches`가 참이면 기기가 다크다.

```js
const applyChoice = (choice) => {
  if (choice === "system") {
    document.documentElement.removeAttribute("data-theme");
  } else {
    document.documentElement.setAttribute("data-theme", choice);
  }
};
```

**왜 이렇게 썼나.** "시스템"이면 속성을 **지운다**. `data-theme="dark"`를 계산해 붙이지 않는다. 속성이 없으면 `:root`의 `color-scheme: light dark`가 기기 설정을 따르고, 기기 설정이 바뀌면 스크립트 없이 화면이 따라 바뀐다(계획 4.3절 3번의 근거).

**`resolved`는 왜 있나.** CSS는 `resolved`가 필요 없다. 필요한 것은 CSS가 닿지 않는 곳이다. 지금은 한 곳, 구글 로그인 단추다. 구글이 그리는 단추라서 모양을 값으로 넘겨야 한다(`pages/Login.jsx:124`).

### 4. 스토어 (`themeStore.js:41-53`)

```js
const initialChoice = readChoice();

const useThemeStore = create((set) => ({
  choice: initialChoice,
  resolved: resolveTheme(initialChoice),
  setChoice: (choice) => {
    storeChoice(choice);
    applyChoice(choice);
    set({ choice, resolved: resolveTheme(choice) });
  },
}));

applyChoice(initialChoice);
```

**무엇을 하나.** `create`는 zustand(작은 상태 관리 라이브러리)의 함수다. 이 앱의 다른 스토어와 같은 방식이다(`docs/study/code/store-catalogStore.md` 2절). `setChoice`가 저장, 속성, 상태 셋을 한 번에 바꾼다.

**왜 이렇게 썼나.**

- 마지막 줄 `applyChoice(initialChoice)`는 `index.html`의 스크립트가 한 일을 한 번 더 한다. 그 스크립트가 돌지 않았을 때(CSP 등)를 위한 것으로 추정한다. 이유를 적은 기록은 찾지 못했다.
- React Context가 아니라 zustand다. 이 앱은 나눠 쓰는 상태를 모두 zustand로 둔다.

**버린 대안.** 선택을 서버에 저장한다. `User`에 설정 칸이 없어 DB 스키마를 바꿔야 한다. 기기마다 따로 정하는 것이 자연스러운 설정이기도 하다(계획 4.3절 선택지 표).

### 5. 듣는 것 둘 (`themeStore.js:55-67`)

```js
window.addEventListener("storage", (event) => {
  if (event.key !== null && event.key !== STORAGE_KEY) return;
  const choice = readChoice();
  applyChoice(choice);
  useThemeStore.setState({ choice, resolved: resolveTheme(choice) });
});
```

**무엇을 하나.** `storage` 이벤트는 한 탭이 `localStorage`를 바꾸면 같은 사이트의 **다른** 탭들이 받는 알림이다. 받은 탭은 값을 다시 읽어 자신을 맞춘다.

**왜 이렇게 썼나.** 독립 검토의 지적이다. 이 줄들이 없으면 탭 하나에서 모드를 바꿔도 다른 탭은 새로 고칠 때까지 옛 모드다. `event.key === null`은 저장소 전체가 지워졌다는 뜻이라 그때도 다시 읽는다.

```js
darkQuery.addEventListener("change", () => {
  const { choice } = useThemeStore.getState();
  if (choice === "system") {
    useThemeStore.setState({ resolved: resolveTheme(choice) });
  }
});
```

**무엇을 하나.** 기기의 설정이 바뀌면 `resolved`를 고친다. `choice`가 `"system"`일 때만이다.

**왜 이렇게 썼나.** 화면의 색은 CSS가 이미 따라 바꾼다. 이 줄은 `resolved`를 읽는 곳(구글 단추)을 위한 것이다.

### 6. `supportsThemeSwitch` (`themeStore.js:69-70`)

```js
export const supportsThemeSwitch =
  typeof CSS !== "undefined" && CSS.supports("color", "light-dark(black, white)");
```

**무엇을 하나.** 브라우저가 `light-dark()`를 아는지 묻는다. `CSS.supports(속성, 값)`은 브라우저가 그 CSS를 아는지 참과 거짓으로 답한다.

**왜 이렇게 썼나.** 독립 검토의 지적이다. `light-dark()`를 모르는 브라우저는 `index.css`의 대체 블록 때문에 항상 다크다. 스위치를 눌러도 아무 일이 없다. 그래서 `ThemeSwitch`가 이 값이 거짓이면 자신을 그리지 않는다(`components/ThemeSwitch.jsx:15`).

**함정.** 처음에는 `light-dark(#000, #fff)`로 썼다. 색 이름 테스트(`palette.test.js`)가 `#` 색을 잡아 떨어졌다. `black`, `white`로 고쳤다. 이 줄에 `#` 색을 다시 적으면 `npm test`가 떨어진다.

## 쓰는 곳

- `components/ThemeSwitch.jsx:12-15`: `choice`, `setChoice`, `supportsThemeSwitch`.
- `pages/Login.jsx:53`, `:124`, `:145`: `resolved`로 구글 단추의 모양을 정한다.
- 스위치는 두 곳에 그려진다: `components/Header.jsx:67`(아이콘만), `pages/MyPage.jsx:365`(글자와 함께).

## 바뀐 역사

- PR-2 (2026-12-30, 커밋 `914c10c`): `themeStore.js`와 `index.html`의 첫 스크립트가 이 커밋에서 처음 생겼다. 독립 검토 뒤에 더한 `storage` 듣기와 `supportsThemeSwitch`도 같은 커밋에 들어 있다.
- PR-2 (커밋 `8e7550e`): 쓰는 곳이 생겼다. `Header.jsx`와 `MyPage.jsx`가 스위치를 그리고 `Login.jsx`가 `resolved`를 읽는다.

## 알려진 한계

- 테스트가 없다. 확인은 일회용 앱의 스크린샷(두 모드)에 기댄다.
- 파일을 불러오는 순간 `window`, `document`, `localStorage`를 쓴다. 브라우저 밖(Node)에서 `import`하면 오류가 난다. 테스트를 쓰려면 브라우저를 흉내 내는 환경이 필요하다.
- 선택은 기기와 브라우저마다 따로다. 로그인해도 따라오지 않는다.
- 저장이 실패해도 알리지 않는다(2절 함정).
- Chromium에서만 확인했다. Firefox와 WebKit은 확인하지 못했다.
- 구글 단추가 두 모드에서 맞게 그려지는지 확인하지 못했다. 로컬에 클라이언트 ID가 없다.

## 고칠 때 볼 것

- 열쇠 이름이나 받는 값을 바꿀 때: `themeStore.js:3`, `:9`와 `index.html:11-12`를 함께 고친다.
- 모드를 하나 더할 때(예: 고대비): `readChoice`의 조건, `index.html`의 조건, `index.css`의 `[data-theme="..."]`, `ThemeSwitch`의 `OPTIONS`. `light-dark()`는 값 둘만 받으므로 셋째 모드는 색 변수를 적는 방법부터 다시 정해야 한다.
- 지우면 안 되는 줄: `applyChoice`의 `removeAttribute`. "시스템"일 때 속성이 남으면 기기 설정을 따르지 않는다.
- 지우면 안 되는 줄: `storage` 듣기의 `event.key !== null` 조건. `event.key !== STORAGE_KEY`만 남기면 저장소 전체를 지운 경우를 놓친다.
- `Login.jsx`의 구글 단추 블록은 `resolvedTheme`이 바뀔 때 다시 돈다. 그 블록의 처음에 상태를 지우는 줄을 더하면 모드를 바꿀 때 그 상태가 사라진다. 로그인 오류가 그렇게 지워지던 것을 고쳤다(PR 기록 4.5절).

## 검수할 때 볼 것

- 화면 코드가 `resolved`를 읽어 색을 정하지 않나? 색은 CSS 변수가 정한다. `resolved`는 CSS가 닿지 않는 곳에만 쓴다.
- 새 코드가 `data-theme`을 직접 붙이거나 떼지 않나? `setChoice`만 그 일을 한다.
- `localStorage`를 `try` 없이 읽는 줄이 생기지 않았나?
- 첫 그림 전에 정해져야 하는 것을 React 안에서 정하고 있지 않나?

## 스스로 답해 볼 질문

1. `choice`가 `"system"`일 때 `applyChoice`가 `data-theme`을 `resolved` 값으로 붙이면, 기기 설정을 바꿨을 때 화면은 어떻게 되나?
2. `index.html`의 스크립트를 지우면 라이트를 고른 사용자는 다크 기기에서 무엇을 보나?
3. 탭 A에서 다크를 고르면 탭 A 자신은 `storage` 이벤트를 받나? 그러면 탭 A의 상태는 누가 바꾸나?
4. `resolved`를 지우면 어느 화면의 무엇이 틀려지나?
5. `light-dark()`를 모르는 브라우저에서 `localStorage`에 `"light"`가 저장돼 있으면 화면은 어느 모드로 그려지나? 스위치는 보이나?
