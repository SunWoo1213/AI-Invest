# `frontend/src/index.css` 와 `frontend/tailwind.config.js`의 `colors`

이 문서는 두 파일을 함께 다룬다. 색 하나가 CSS 변수(`index.css`)와 Tailwind 클래스 이름(`tailwind.config.js`) 두 곳에 걸쳐 정의되고, 한쪽만 고치면 다른 쪽이 어긋나기 때문이다. 아래 줄 번호는 PR-1 커밋(`pr-design-d1/tokens`)의 것이다.

## 한 줄 요약

화면이 쓰는 색에 쓰임새의 이름(`surface`, `rise` 등 26개)을 붙이고, 이름마다 라이트와 다크의 값을 한 줄에 적는다. 이 정의가 없으면 모드를 하나 더하거나 색 하나를 고칠 때 모든 화면 파일의 클래스를 따로 고쳐야 한다.

## 생긴 계기

- 방향 계획서 `docs/harness/records/project/design-refresh-plan-2026-12-29.md` 4.2절(두 층), 4.3절(두 모드를 적는 방법), 4.4절(다크 값의 규칙), 4.5절(가격의 색).
- PR 기록: `docs/harness/records/project/design-d1-tokens-2026-12-30.md`.
- 그 전의 `index.css`는 9줄이었고 `body`의 색 한 줄만 있었다. `tailwind.config.js`의 `theme.extend`는 비어 있었다(`git show origin/main:frontend/src/index.css`).

## 구성 요소

토큰은 디자인 값에 붙인 이름이다. 여기서는 CSS 변수로 적는다. CSS 변수는 `--이름: 값;`으로 정하고 `var(--이름)`으로 읽는다.

### 1. 바탕 층 (`index.css:6-52`)

```css
:root {
  --white: #ffffff;
  --gray-88: #1a1f26;
  --red-60: #d0202a;
```

**무엇을 하나.** 색 자체에 이름을 붙인다. 47개다. `:root`는 문서의 맨 위 요소(`<html>`)를 가리키므로 모든 요소가 이 변수를 읽을 수 있다.

**왜 이렇게 썼나.**

- 화면 코드는 이 층을 직접 쓰지 않는다. 계획 4.2절이 Primer의 문장("should never be used directly in code or design")을 근거로 든다. `tailwind.config.js`에도 이 이름들은 없다. 그래서 `bg-gray-88` 같은 클래스는 만들어지지 않는다.
- 이름 끝의 숫자는 어두운 정도를 나타내는 것으로 보인다(88이 60보다 어둡다). 숫자를 정한 규칙을 적은 기록은 찾지 못했다. 추정이다.
- 값은 `#rrggbb` 여섯 자리로만 적는다. 대비 테스트가 이 모양만 읽는다(`tokens.contrast.test.js:9`).

**버린 대안.** Tailwind의 `slate`, `emerald` 단계에 변수를 끼워 화면 코드를 그대로 두는 길. `slate-800`이 흰색을 뜻하게 되어 이름이 거짓말을 한다(계획 4.2절의 "나").

**함정.** 세 자리(`#fff`)나 `rgb()`로 적으면 테스트의 정규식이 그 줄을 놓친다. 그 값을 쓰는 역할을 계산할 때 "unknown primitive" 오류가 난다(`tokens.contrast.test.js:14`).

### 2. 역할 층 (`index.css:55-81`)

```css
  --bg: light-dark(var(--gray-5), var(--gray-100));
  --surface: light-dark(var(--white), var(--gray-88));
  --rise: light-dark(var(--red-60), var(--red-45));
```

**무엇을 하나.** 쓰임새의 이름 26개를 정한다. `light-dark(A, B)`는 CSS 함수다. 그 요소의 `color-scheme`이 `light`면 A, `dark`면 B가 된다.

| 묶음 | 역할 |
|---|---|
| 바탕 | `bg`(화면), `surface`(카드), `surface-inset`(카드 안의 칸), `surface-raised`(올라온 면), `surface-overlay`(떠 있는 창) |
| 글자 | `text`, `text-muted`, `text-subtle`, `link` |
| 선 | `border`, `border-strong`, `focus` |
| 행동 | `accent`, `accent-hover`, `on-accent`(accent 위의 글자), `accent-soft` |
| 가격 | `rise`, `fall`, `flat` |
| 상태 | `success`, `warning`, `danger`와 각각의 `-soft` |
| 그 밖 | `star`(즐겨찾기 별) |

묶음과 역할의 뼈대는 계획 4.2절의 표에서 왔다. `-soft`, `-hover`, `text-subtle`, `star`는 그 표에 없고 이 PR에서 더했다. 계획은 "정확한 목록은 D1의 설계서가 정한다"고 적는데, 따로 쓴 설계서는 없다. 더한 이유를 적은 기록은 찾지 못했다. 화면이 쓰던 색을 대어 보다 생긴 것으로 추정한다.

**왜 이렇게 썼나.**

- 한 역할의 두 값이 한 줄에 있다. 모드마다 블록을 따로 두면 한쪽만 고치는 실수가 생긴다(계획 4.3절 선택지 표).
- `rise`와 `danger`를 따로 둔다. 한국에서는 오름이 빨강이라 "빨강 = 나쁨"이 아니다(계획 4.2절 근거, 4.5절).
- 다크에서 면이 위에 놓일수록 밝다. `bg`는 `--gray-100`(`#0f1216`), `surface`는 `--gray-88`(`#1a1f26`), `surface-raised`는 `--gray-84`, `surface-overlay`는 `--gray-76`이다. 계획 4.4절의 Carbon 규칙이다. `surface-inset`(`--gray-92`)은 카드보다 어둡고 화면 바탕보다는 밝다.
- 모드마다 빨강과 파랑의 값이 다르다. 밝은 바탕용 빨강은 짙은 바탕에서 대비가 모자란다(계획 4.5절의 잰 값).

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| 변수를 색의 세 숫자(`30 41 59`)로 적고 모드마다 블록 | 값을 읽기 어렵다. "시스템"일 때 스크립트가 필요하다. 예비 길로 남겼다(계획 4.3절) |
| 요소별 토큰(`--button-bg` 등)까지 세 층 | 계획 4.2절의 "라" |

**함정.**

- `--shadow-color`(`:81`)는 `rgb(... / 0.08)`으로 적은 그림자 색이다. 역할 26개에 들지 않고, 대비 테스트도 읽지 않는다. Tailwind 설정에도 없다.
- 이 커밋에는 `:root`에 `color-scheme`이 없다. `color-scheme`을 정하지 않으면 `light-dark()`는 라이트 값을 낸다(CSS 규격의 동작이다. 이 커밋에서는 역할을 쓰는 화면이 없어 브라우저로 확인하지 않았다). PR-2가 `color-scheme: light dark`를 더한다.

### 3. 모드를 받는 자리 (`index.css:84-90`)

```css
[data-theme="light"] {
  color-scheme: light;
}

[data-theme="dark"] {
  color-scheme: dark;
}
```

**무엇을 하나.** `<html data-theme="dark">`처럼 속성이 붙으면 그 요소와 자식들이 그 모드로 그려진다. `color-scheme`은 요소가 어느 모드로 그려지는지를 브라우저에 알리는 속성이다. 스크롤바와 체크박스 같은 기본 요소도 따라 바뀐다(계획 4.3절 2번).

**왜 이렇게 썼나.** 선택자가 `:root[data-theme]`이 아니라 `[data-theme]`이다. 화면의 일부에만 속성을 붙여 그 부분만 다른 모드로 그릴 수 있다. 지금 그렇게 쓰는 곳은 없다.

**함정.** 이 커밋에는 `data-theme`을 붙이는 코드가 없다. PR-2의 `store/themeStore.js`와 `index.html`의 스크립트가 붙인다.

### 4. 대체 블록 (`index.css:92-123`)

```css
@supports not (color: light-dark(#000, #fff)) {
  :root {
    color-scheme: dark;
    --bg: var(--gray-100);
    --surface: var(--gray-88);
```

**무엇을 하나.** `@supports not (...)`은 브라우저가 괄호 안의 CSS를 모를 때만 적용된다. `light-dark()`를 모르는 브라우저에 역할마다 다크 값을 그대로 준다.

**왜 이렇게 썼나.** `light-dark()`는 Chrome 123, Firefox 120, Safari 17.5부터 돈다(계획 4.3절 "대가"). 이 블록이 없으면 그보다 오래된 브라우저에서 역할 변수가 값을 갖지 못해 색이 나오지 않는다. 다크를 고른 이유: 그때까지 앱이 다크뿐이었다.

**함정.** 역할을 더하면 이 블록에도 같은 줄을 더해야 한다. 빠뜨리면 대비 테스트의 둘째 묶음이 떨어진다(`tokens.contrast.test.js:102-106`). 값이 다크 값과 다르게 적혀도 떨어진다.

### 5. `body` (`index.css:125-129`)

```css
@layer base {
  body {
    @apply bg-slate-900 text-slate-50 m-0 p-0;
  }
}
```

`origin/main`과 같은 줄이다. 이 커밋은 화면을 바꾸지 않으므로 그대로 두었다. `@apply`는 Tailwind 클래스를 CSS 안에서 펼쳐 쓰는 지시어다.

### 6. Tailwind에 잇기 (`tailwind.config.js:3`, `:11`, `:14-55`)

```js
const role = (name) => `color-mix(in srgb, var(--${name}) calc(<alpha-value> * 100%), transparent)`;
```

**무엇을 하나.** 역할 이름을 받아 Tailwind가 쓸 색 문자열을 만든다. `role('surface')`를 `colors.surface.DEFAULT`에 두면 `bg-surface`, `text-surface`, `border-surface` 같은 클래스가 생긴다.

- `color-mix(in srgb, 색 N%, transparent)`는 색을 투명과 섞는 CSS 함수다. N이 50이면 반투명이다.
- `<alpha-value>`는 Tailwind가 투명도(0에서 1)를 넣는 자리다. `bg-surface/50`이면 0.5가 들어가고 `calc(0.5 * 100%)`가 된다.
- 백틱(`` ` ``)으로 감싼 글자는 템플릿 문자열이다. `${name}` 자리에 값이 들어간다.

**왜 이렇게 썼나.** 변수를 `var(--surface)`만으로 이으면 `bg-surface/50` 클래스가 경고 없이 만들어지지 않는다. 이 앱은 투명도가 붙은 색을 109번 쓴다(둘 다 계획 4.3절 근거의 문장이다).

```js
        surface: {
          DEFAULT: role('surface'),
          inset: role('surface-inset'),
```

`DEFAULT`는 뒤에 붙는 이름이 없을 때의 값이다. `bg-surface`는 `DEFAULT`, `bg-surface-inset`은 `inset`이다.

```js
  darkMode: ['selector', '[data-theme="dark"]'],
```

`dark:` 접두어가 어떤 조건에서 켜지는지를 정한다. 드물게 모드마다 모양 자체가 달라야 할 때를 위한 것이다(계획 4.3절 5번). 지금 `dark:`를 쓰는 화면 코드는 없다.

**버린 대안.** `colors`를 `extend` 밖에 둔다. 그러면 Tailwind의 기본 색(`slate` 등)이 모두 사라진다. 이 커밋에서는 화면이 아직 그 색을 쓴다.

**함정.**

- CSS의 변수 이름은 `--surface-inset`인데 설정의 열쇠는 `surface.inset`으로 나뉜다. `on-accent`는 나누지 않고 `'on-accent'` 한 열쇠다. `accent.on`으로 두면 클래스가 `text-accent-on`이 된다.
- `text` 역할의 글자색 클래스는 `text-text`다. `text-`가 "글자색" 접두어이고 `text`가 역할 이름이다.
- 색 열쇠 `border.DEFAULT`는 `border-border` 클래스를 만든다. 테두리의 기본색(`border`만 적었을 때의 색)은 이 커밋에서 바뀌지 않는다.
- `darkMode`의 선택자는 `[data-theme="dark"]`만 본다. 사용자가 "시스템"을 고르고 기기가 다크일 때는 속성이 없으므로 `dark:`가 켜지지 않는다. `dark:`를 쓰기 시작하면 이 점을 먼저 풀어야 한다.

## 쓰는 곳

- PR-1 커밋에서는 역할 클래스를 쓰는 화면이 없다. 변수를 읽는 것은 `frontend/src/tokens.contrast.test.js`뿐이다.
- PR-2에서 모든 살아 있는 화면과 `components/ui/`가 쓴다.

## 바뀐 역사

- PR-1 (2026-12-30, 커밋 `0a18cdd`): 두 층, 대체 블록, `role` 함수, `darkMode`가 이 PR에서 처음 생겼다.

## 알려진 한계

- `light-dark()`를 모르는 브라우저에서는 다크만 나온다.
- Chromium에서만 확인했다. Firefox와 WebKit은 확인하지 못했다.
- 역할 목록이 세 곳에 있다: `index.css`의 역할 줄, 대체 블록, `tailwind.config.js`. 테스트가 셋이 맞는지 본다. 사람이 맞춰 적어야 하는 것은 그대로다.
- `border`(보통 테두리)는 바탕과의 대비가 낮다. `surface` 위에서 라이트 1.28, 다크 1.38이다(대비 테스트와 같은 식을 `node`로 돌려 잰 값). 대비 테스트의 짝에 없다. 꾸미는 선으로 보고 뺀 것으로 추정한다. 꼭 읽어야 하는 선에는 `border-strong`을 쓴다.

## 고칠 때 볼 것

- 역할을 더할 때: (1) `index.css`의 역할 줄, (2) 대체 블록, (3) `tailwind.config.js`의 `colors`, (4) `tokens.contrast.test.js`의 짝 목록. 넷을 함께 고친다. 1~3 가운데 하나를 빠뜨리면 테스트가 떨어진다. 4는 빠뜨려도 떨어지지 않는다.
- 색 값을 고칠 때: 바탕 층의 값을 고치면 그 값을 가리키는 모든 역할이 바뀐다. 역할 하나만 바꾸려면 새 바탕 값을 더하고 역할이 그것을 가리키게 한다.
- 지우면 안 되는 줄: `role` 함수 안의 `<alpha-value>`. 지우면 `/50` 같은 투명도 클래스가 경고 없이 사라진다.
- 지우면 안 되는 줄: 대체 블록의 `color-scheme: dark`. 지우면 오래된 브라우저에서 스크롤바와 입력 칸이 밝게 그려진다(추정. 그런 브라우저로 확인하지 못했다).
- 역할 줄은 `light-dark(var(--a), var(--b));` 모양으로만 적는다. 색을 바로 적으면(`light-dark(#fff, #000)`) 테스트의 정규식이 그 역할을 놓치고, 목록 비교가 떨어진다.

## 검수할 때 볼 것

- 새 역할이 "무슨 색인가"가 아니라 "어디에 쓰나"로 이름 지어졌나? `--light-green`은 바탕 층의 이름이다.
- 새 역할에 두 모드의 값이 따로 정해졌나, 한 값을 두 번 적었나?
- 새 역할의 짝이 대비 테스트에 들어갔나? 어느 바탕 위에 쓰일지 물어본다.
- 화면 코드가 바탕 층을 `var(--gray-88)`처럼 직접 읽지 않나?
- 값을 바꾼 PR이 화면 스크린샷을 두 모드로 붙였나?

## 스스로 답해 볼 질문

1. `role` 함수를 `(name) => \`var(--${name})\``로 바꾸면 `bg-surface`와 `bg-surface/50`은 각각 어떻게 되나?
2. `--surface`의 다크 값만 바꾸고 대체 블록을 고치지 않으면 어느 테스트가 떨어지나?
3. `rise`와 `danger`가 지금 둘 다 빨강 계열인데 왜 역할을 따로 두나?
4. `<html>`에 `data-theme`이 없고 `:root`에 `color-scheme`도 없으면 `--bg`는 어느 값인가?
5. `colors`를 `extend` 밖으로 옮기면 PR-1 커밋의 화면은 어떻게 되나?
