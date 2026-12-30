# 디자인 PR-1 학습 기록: 색 역할 토큰과 대비 검사 (2026-12-30)

브랜치 `pr-design-d1/tokens`, 커밋 `0a18cdd`. 기준은 `origin/main`이다. 방향 계획서는 `docs/harness/records/project/design-refresh-plan-2026-12-29.md`이고, 아래에서 "계획 4.2절"처럼 가리킨다. 이 PR은 색의 이름을 **정의만** 한다. 어떤 화면도 그 이름을 아직 쓰지 않는다. 화면을 옮기는 일은 PR-2(`design-d2-screens-2026-12-30.md`)다.

## 1. 문제

- 색이 화면 코드에 직접 적혀 있었다. 커밋 메시지는 541번이라고 적는다(`git show pr-design-d1/tokens`의 본문. 이 기록을 쓰면서 다시 세지 않았다).
- 색의 기준 파일이 없었다. `origin/main`의 `frontend/src/index.css`는 9줄이고 `body`의 색 한 줄만 있다. `tailwind.config.js`의 `theme.extend`는 빈 객체였다.
- 그래서 라이트 모드를 더하려면 모든 화면의 클래스를 하나씩 고쳐야 했다.
- 프론트에는 테스트가 없었다(`docs/study/code/store-catalogStore.md`의 "알려진 한계"). 색 값이 읽기 기준에 못 미쳐도 알 방법이 없었다.

## 2. 선택지와 선택

### 2.1 색 이름의 구조

토큰은 디자인 값에 붙인 이름이다. 여기서는 CSS 변수(`--surface` 같은 것)로 적는다.

| 선택지 | 판단 | 근거 |
|---|---|---|
| 가. Tailwind의 `dark:`를 화면 코드에 붙인다 | 고르지 않았다. 고칠 곳이 두 배가 된다 | 계획 4.2절 |
| 나. `slate`, `emerald` 단계의 값을 변수로 바꿔 끼운다 | 고르지 않았다. `slate-800`이 흰색을 뜻하게 되어 이름이 거짓말을 한다 | 계획 4.2절 |
| **다. 바탕 층과 역할 층의 CSS 변수** | **골랐다** | 계획 4.2절. IBM Carbon과 Primer의 문장이 그 절에 있다 |
| 라. 요소별 토큰까지 세 층 | 고르지 않았다 | 계획 4.2절 |
| 마. 토큰 변환 도구 | 고르지 않았다. 웹 하나뿐이다 | 계획 4.2절 |

- 바탕 층: 색 자체. `--gray-88`, `--red-60` 같은 이름. 47개다(`index.css:6-52`).
- 역할 층: 쓰임새의 이름. `--surface`, `--rise` 같은 이름. 26개다(`index.css:55-80`). 그림자 색 `--shadow-color`는 따로 한 줄이다(`index.css:81`).

대가: 이름이 한 겹 더 생긴다. 색 하나를 고치려면 "어느 역할이 어느 바탕 값을 가리키나"를 따라가야 한다.

### 2.2 두 모드의 값을 적는 방법

| 선택지 | 판단 | 근거 |
|---|---|---|
| **`light-dark()`와 `color-mix()`** | **골랐다.** 한 역할의 두 값이 한 줄에 있다. Tailwind의 투명도 클래스(`bg-surface/50`)가 산다 | 계획 4.3절 3번 |
| 변수를 `var(--surface)`만으로 잇는다 | 고르지 않았다. 투명도 클래스가 경고 없이 만들어지지 않는다 | 계획 4.3절 "3번의 다른 길" |
| 변수를 색의 세 숫자로 적고 모드마다 블록을 둔다 | 예비 길로 남겼다 | 계획 4.3절 선택지 표 |
| Tailwind 4로 먼저 올린다 | 고르지 않았다 | 계획 4.3절 선택지 표 |

- `light-dark(A, B)`는 CSS 함수다. 그 요소의 `color-scheme`이 `light`면 A, `dark`면 B가 된다.
- `color-mix(in srgb, 색 N%, transparent)`는 색을 투명과 섞는 CSS 함수다. Tailwind가 `<alpha-value>` 자리에 투명도를 넣는다.

대가: `light-dark()`는 Chrome 123, Firefox 120, Safari 17.5부터 돈다(계획 4.3절 "대가"). 그보다 오래된 브라우저를 위해 다크 값을 그대로 주는 대체 블록을 두었다(`index.css:92-123`). 그 브라우저에서는 라이트 모드가 없다.

### 2.3 다크의 값

계획 4.4절은 PR-1(계획의 D1)에서 다크 값을 "지금의 slate 값 그대로" 옮기라고 적는다. 이 PR은 그렇게 하지 않았다. 다크 값을 새 회색으로 정했다(`index.css:17-23`). 이유는 사용자의 2026-12-30 결정이고, PR-2 기록의 "계획과 달라진 것" 절에 적었다. 이 PR에서는 어떤 화면도 토큰을 쓰지 않으므로 값이 달라도 화면은 그대로다(5절의 비교).

### 2.4 테스트 도구

Vitest(Vite 위에서 도는 테스트 실행기)를 넣었다. 커밋 메시지는 "승인 #7"이라고 적고, 계획 4.7절은 "Vitest는 이미 승인된 의존성이다(1.1절)"라고 적는다. 대가: `package-lock.json`이 273줄 바뀌었다(`git show pr-design-d1/tokens --stat`).

## 3. 바꾼 코드

### 3.1 `frontend/src/index.css`

전 (`origin/main`, 파일 전체):

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  body {
    @apply bg-slate-900 text-slate-50 m-0 p-0;
  }
}
```

후 (더한 것 가운데 일부. `body` 블록은 그대로 두었다):

```css
:root {
  --gray-88: #1a1f26;
  --red-45: #ff6b73;
  --red-60: #d0202a;

  --surface: light-dark(var(--white), var(--gray-88));
  --rise: light-dark(var(--red-60), var(--red-45));
}

[data-theme="dark"] {
  color-scheme: dark;
}

@supports not (color: light-dark(#000, #fff)) {
  :root {
    color-scheme: dark;
    --surface: var(--gray-88);
  }
}
```

| 줄 | 이유 |
|---|---|
| `--gray-88: #1a1f26;` | 바탕 층. 색 자체에 이름을 붙인다. 화면 코드는 이 이름을 쓰지 않는다(계획 4.2절) |
| `--surface: light-dark(...)` | 역할 층. 한 줄에 두 모드의 값을 적는다(계획 4.3절 3번) |
| `--rise`의 두 값이 다르다 | 밝은 바탕용 빨강은 짙은 바탕에서 대비가 모자란다(계획 4.5절의 잰 값) |
| `[data-theme="dark"] { color-scheme: dark; }` | 사용자가 고른 모드를 `<html>`의 속성으로 받는다(계획 4.3절 2번). 이 PR에서는 그 속성을 붙이는 코드가 아직 없다 |
| `@supports not (...)` | `light-dark()`를 모르는 브라우저에 다크 값을 준다(계획 4.3절 "대가") |
| `body`의 `bg-slate-900` 그대로 | 이 PR은 화면을 바꾸지 않는다 |

### 3.2 `frontend/tailwind.config.js`

전:

```js
  theme: {
    extend: {},
  },
```

후 (일부):

```js
const role = (name) => `color-mix(in srgb, var(--${name}) calc(<alpha-value> * 100%), transparent)`;

  darkMode: ['selector', '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        bg: role('bg'),
        surface: {
          DEFAULT: role('surface'),
          inset: role('surface-inset'),
```

| 줄 | 이유 |
|---|---|
| `role` 함수 | 역할 26개에 같은 문자열을 되풀이하지 않는다. `<alpha-value>`가 있어야 `bg-surface/50`이 만들어진다(계획 4.3절 3번) |
| `darkMode: ['selector', ...]` | 드물게 모드마다 모양이 달라야 할 때 `dark:`를 쓸 수 있게 한다(계획 4.3절 5번). 지금 `dark:`를 쓰는 화면 코드는 없다(`grep -rn "dark:" frontend/src`로 확인) |
| `extend.colors` | `extend` 안에 두어 Tailwind의 기본 색(`slate` 등)을 지우지 않는다. 화면이 아직 그 색을 쓴다 |

### 3.3 `frontend/src/tokens.contrast.test.js` (새 파일, 106줄)

CSS 파일을 글자로 읽어 역할마다 두 모드의 색을 찾고, 정해 둔 짝의 대비를 계산한다. 설명은 `docs/study/tests/tokens.contrast.test.md`.

### 3.4 `.github/workflows/ci.yml`, `CLAUDE.md`, `frontend/package.json`

전 (`ci.yml`):

```yaml
      - run: npm run lint
      - run: npm run build
```

후:

```yaml
      - run: npm run lint
      - run: npm test
      - run: npm run build
```

`package.json`에 `"test": "vitest run"`과 `"vitest": "^5.1.2"`를 더했다. `CLAUDE.md`의 명령 표에도 `npm test`를 넣었다. 이유: 테스트가 CI에서 돌지 않으면 색 값을 고친 PR이 기준에 못 미쳐도 병합된다(계획 4.7절의 표, "CI의 프론트 작업에서 돈다").

## 4. 독립 검토가 바꾼 것

이 PR만 따로 받은 검토는 없다. PR-2의 독립 검토(작성자의 결론을 넘기지 않은 새 에이전트)가 두 PR의 코드를 함께 보았고, 그 지적 가운데 이 PR에 들어간 것은 하나다.

- CI에 `npm test`가 없었다. 더했다(3.4절).

같은 검토는 대비 테스트가 "설정 파일의 역할 목록이 CSS의 역할 목록과 같다"를 확인하게 하라고도 했다. 이 커밋의 테스트는 두 줄을 함께 갖고 있다(`tokens.contrast.test.js:88-89`). 개수가 20 이상인지, 그리고 두 목록이 같은지다.

## 5. 검증 결과

| 명령 | 결과 |
|---|---|
| `npm run lint` | 오류 없음 |
| `npm test` | 145개 통과 |
| `npm run build` | 성공 |

145의 내역은 테스트 파일에서 셀 수 있다. 글자 짝 47개와 그림 짝 12개에 두 모드를 곱해 118개, 목록 비교 1개, 대체 값 26개다.

**화면이 그대로인지.** 일회용 앱(SQLite, 시연 자료, LLM 꺼짐)을 이 브랜치로 띄워 13개 화면을 찍고(너비 1280, 다크), `main`의 스크린샷과 픽셀 단위로 비교했다.

- 9개가 같았다.
- 나머지 4개는 자산 상세 화면이다. 다른 곳은 가로 62, 세로 9 픽셀의 상자 하나였고, 그 자리는 조회 시각을 찍는 줄이다. 이 줄은 요청한 시각이라 찍을 때마다 다르다.

**일부러 실패시킨 경우 1: `lang`.** 처음에는 `index.html`의 `lang="en"`을 `lang="ko"`로도 바꿨다. 같은 비교에서 모든 화면이 달랐다. 한글 글자가 다른 글꼴로 그려졌고 마이페이지는 20픽셀 길어졌다. `lang`은 화면을 바꾸는 변경이므로 PR-2로 옮겼다. 계획 4.6절은 `lang`을 화면이 그대로인 단계(D0)에 두었는데, 이 비교로 그 가정이 틀렸음을 알았다.

**일부러 실패시킨 경우 2: 대비.** 구현 에이전트가 `--red-60`을 대비가 낮은 값으로 바꾸고 `npm test`를 돌렸다. 종료 코드 1로 실패했다. 값을 되돌렸다. 어느 줄이 실패했는지는 기록에 남아 있지 않다. `--red-60`은 `--rise`의 라이트 값이므로(`index.css:71`) `light: rise / ...` 줄들이었을 것으로 추정한다.

**확인하지 못한 것.** Firefox와 WebKit에서 `light-dark()`가 같은 결과를 내는지. Chromium만 돌렸다. 계획 4.3절은 D1에서 이 확인을 하라고 적는다. 하지 않았다.

## 6. 결과

- 병합해도 사용자가 보는 화면은 달라지지 않는다(5절의 비교).
- 역할 클래스 26개(`bg-surface`, `text-rise` 등)를 쓸 수 있게 된다.
- 프론트에 첫 테스트가 생기고 CI가 돌린다.

## 7. 배운 개념

- **토큰의 두 층.** 바탕 층은 "무슨 색인가", 역할 층은 "어디에 쓰나"다. 모드가 바뀌면 역할의 이름은 그대로이고 값만 바뀐다(계획 4.2절의 Carbon 인용).
- **`light-dark()`와 `color-scheme`.** `color-scheme`은 그 요소가 어느 모드로 그려지는지를 브라우저에 알리는 CSS 속성이다. `light-dark()`는 그 값을 보고 둘 중 하나를 고른다. 스크롤바 같은 기본 요소도 `color-scheme`을 따른다(계획 4.3절 2번).
- **`<alpha-value>`.** Tailwind가 색 문자열에서 이 자리를 찾아 투명도를 넣는다. 이 자리가 없는 색에는 `/50` 같은 투명도 클래스가 만들어지지 않는다(계획 4.3절).
- **대비(contrast ratio).** 두 색의 밝기 비율이다. WCAG(웹 접근성 기준) 2.2는 글자에 4.5:1, 꼭 읽어야 하는 선과 아이콘에 3:1을 요구한다(계획 4.4절).
- **`@supports not`.** 브라우저가 어떤 CSS를 모를 때만 적용되는 블록이다.
- **픽셀 비교가 잡는 것.** 코드에서는 한 낱말인 `lang`이 글꼴을 바꾼다는 것을 읽어서는 알기 어렵다. 찍어서 비교하니 드러났다.

## 8. 남긴 것

| 하지 않은 것 | 어디로 |
|---|---|
| 화면이 역할 클래스를 쓰게 옮기기 | PR-2 |
| 모드 선택(시스템, 라이트, 다크)과 `<head>`의 스크립트 | PR-2 |
| `lang="ko"`, Pretendard 글꼴, 리포트 본문(`prose`)의 색 | PR-2 |
| 화면 코드에 색을 직접 쓰면 떨어지는 검사 | PR-2 (`palette.test.js`) |
| Firefox, WebKit 확인 | 정해지지 않았다 |
| 테스트가 보는 짝의 목록은 손으로 적는다. 화면이 실제로 쓰는 짝과 맞는지는 테스트가 모른다 | 정해지지 않았다. `docs/study/tests/tokens.contrast.test.md`의 "빈틈" |
