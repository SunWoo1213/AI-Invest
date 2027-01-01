# `frontend/src/tokens.contrast.test.js`

대상 코드의 설명은 `docs/study/code/frontend-tokens.md`. 아래 줄 번호는 PR-1 커밋(`0a18cdd`)의 것이다. PR-2(커밋 `914c10c`, `8e7550e`, `1a32e9d`)는 이 테스트 파일을 고치지 않았으므로 지금도 같다. 돌리는 명령은 `cd frontend && npm test`다.

## 이 파일이 지키는 것

1. 글자색과 바탕색으로 함께 쓰일 역할의 짝이 두 모드에서 읽기 기준을 넘는다. 글자는 4.5:1, 꼭 읽어야 하는 선과 아이콘은 3:1이다(WCAG 2.2의 1.4.3과 1.4.11, 계획서 `design-refresh-plan-2026-12-29.md` 4.4절).
2. 역할 목록이 세 곳에서 같다: `index.css`의 역할 줄, `tailwind.config.js`의 `role('...')`, `index.css`의 대체 블록.

대비(contrast ratio)는 두 색의 밝기 비율이다. 1:1이면 같은 밝기이고 21:1이 검정과 흰색이다.

브라우저를 띄우지 않는다. CSS 파일을 글자로 읽고 계산한다. 그래서 빠르고, 화면이 그 색을 실제로 어디에 쓰는지는 모른다.

PR-2부터 화면이 역할 색을 실제로 쓴다. 이 테스트가 떨어지면 사용자가 보는 색이 기준에 못 미친다는 뜻이다. PR-1에서는 정의만 있었다. 화면 코드가 역할이 아닌 색을 쓰지 못하게 하는 것은 옆의 `palette.test.js`가 맡는다(`docs/study/tests/palette.test.md`). 둘을 합쳐 `npm test`는 185개였다(이 파일 145, 색 이름 40). D3 홈(2027-01-01) 뒤로 이 파일은 151개다.

`index.css`는 PR-2에서 길어졌다. 테스트가 파일을 자르는 방식은 그대로 돈다. `@supports not` 뒤의 첫 `@layer`(`index.css:126`)가 여전히 대체 블록의 바로 다음이다.

## 준비하는 코드

### CSS를 읽어 색을 찾는다 (`:4-27`)

```js
const css = readFileSync(new URL("./index.css", import.meta.url), "utf8");
const [mainCss, afterMain = ""] = css.split("@supports not");
const [fallbackCss] = afterMain.split("@layer");
```

- `readFileSync`는 Node의 파일 읽기 함수다. `import.meta.url`은 이 테스트 파일의 주소라서, 어디서 돌려도 옆의 `index.css`를 찾는다.
- `@supports not`이라는 글자에서 파일을 둘로 자른다. 앞이 보통 정의, 뒤가 대체 블록이다. 뒤쪽은 `@layer`에서 한 번 더 잘라 대체 블록만 남긴다.
- `afterMain = ""`은 기본값이다. `@supports not`이 없으면 빈 글자가 되어 다음 줄이 오류를 내지 않는다. 그때는 대체 값 테스트가 모두 떨어진다.

```js
const primitives = Object.fromEntries(
  [...mainCss.matchAll(/--([\w-]+):\s*(#[0-9a-fA-F]{6});/g)].map((match) => [match[1], match[2]])
);
```

`--이름: #여섯자리;` 모양의 줄을 모두 찾아 `{이름: 색}` 사전으로 만든다. `matchAll`은 정규식에 맞는 곳을 모두 돌려준다. 괄호로 묶은 부분이 `match[1]`, `match[2]`다.

```js
const roles = Object.fromEntries(
  [...mainCss.matchAll(/--([\w-]+):\s*light-dark\(var\(--([\w-]+)\),\s*var\(--([\w-]+)\)\);/g)].map((match) => [
    match[1],
    { light: resolvePrimitive(match[2]), dark: resolvePrimitive(match[3]) },
  ])
);
```

`--이름: light-dark(var(--a), var(--b));` 모양의 줄을 찾아 `{이름: {light: 색, dark: 색}}`으로 만든다. `resolvePrimitive`는 바탕 층에 없는 이름을 만나면 오류를 던진다(`:12-16`). 오타를 조용히 넘기지 않으려는 것이다.

`--shadow-color`는 `rgb()`로 적혀 있어 이 정규식에 맞지 않는다. 그래서 역할은 26개로 읽힌다(D3 홈 뒤로 28개).

### 대비를 계산한다 (`:29-39`)

```js
const channel = (hex, index) => {
  const value = parseInt(hex.slice(1 + index * 2, 3 + index * 2), 16) / 255;
  return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
};

const luminance = (hex) => 0.2126 * channel(hex, 0) + 0.7152 * channel(hex, 1) + 0.0722 * channel(hex, 2);

const contrast = (foreground, background) => {
  const [lighter, darker] = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  return (lighter + 0.05) / (darker + 0.05);
};
```

WCAG가 정한 식이다. `channel`은 `#rrggbb`에서 빨강, 초록, 파랑 가운데 하나를 꺼내 0에서 1 사이의 수로 바꾸고, 눈이 느끼는 밝기에 맞게 편다. `luminance`는 셋을 눈의 민감도(초록이 가장 크다)로 더한다. `contrast`는 밝은 쪽을 위에 두고 나눈다.

**왜 라이브러리를 쓰지 않았나.** 식이 열 줄이다. 의존성을 더하지 않았다(추정. 견주어 본 기록은 없다).

### 짝의 목록 (`:45-77`)

```js
const TEXT_PAIRS = {
  text: ["bg", "surface", "surface-inset", "surface-raised", "surface-overlay", "accent-soft", ...],
  "text-subtle": ["bg", "surface", "surface-inset", "surface-raised"],
  rise: ["bg", "surface", "surface-inset", "rise-soft"],
```

열쇠가 글자색, 값이 그 글자가 놓일 바탕들이다. `TEXT_PAIRS`는 4.5, `GRAPHIC_PAIRS`(`border-strong`, `focus`, `star`)는 3을 넘어야 한다.

**짝을 왜 이렇게 골랐나.** 모든 역할을 모든 바탕에 대어 보지 않는다. 쓰일 짝만 적었다. 예를 들어 `text-subtle`의 목록에는 `surface-overlay`가 없다. 그 짝은 다크에서 4.26이라 기준에 못 미친다(같은 식을 `node`로 돌려 잰 값). `border-strong`과 `surface-overlay`도 다크에서 2.92라 목록에 없다. "이 짝은 쓰지 않는다"는 약속을 목록에서 빼는 것으로 적은 셈이다. 짝마다 고른 이유를 적은 기록은 찾지 못했다.

PR-2의 공용 요소가 쓰는 짝은 이 목록에 있다. `components/ui/Badge.jsx`, `Notice.jsx`, `ui/styles.js`를 읽어 맞춰 보았다.

| 요소 | 글자 / 바탕 | 목록의 자리 |
|---|---|---|
| `Badge`의 `accent` | `accent` / `accent-soft` | `:63` |
| `Badge`의 `solid`, 단추의 `primary` | `on-accent` / `accent`, `accent-hover` | `:64` |
| `Badge`의 `success`, `warning` | `success` / `success-soft`, `warning` / `warning-soft` | `:68-69` |
| `Notice`의 `warning`, `danger` | `text` / `warning-soft`, `danger-soft` | `:49-59` |
| 꺼진 단추 | `text-subtle` / `surface-inset` | `:61` |
| 초점 테두리(`index.css:131-134`) | `focus` / 다섯 바탕 | `:75` |

화면 파일 전체를 이렇게 맞춰 보지는 않았다. 화면이 쓰는 모든 짝이 목록에 있는지는 확인하지 못했다.

## 테스트마다

### `역할을 index.css에서 읽는다` (`:87-90`)

```js
expect(configRoles.length).toBeGreaterThanOrEqual(20);
expect(Object.keys(roles).sort()).toEqual([...configRoles].sort());
```

- **왜 있나.** 두 가지 사고를 막는다. 첫째, CSS에 역할을 더하고 Tailwind 설정에는 더하지 않는 것(또는 그 반대). 그러면 클래스가 없거나, 클래스는 있는데 색이 없다. 둘째, 정규식이 아무것도 찾지 못하는 것. 그러면 아래의 `it.each`가 돌 것이 없어 테스트가 "통과"로 끝난다.
- **무엇을 확인하나.** `tailwind.config.js`에서 `role('이름')`으로 읽은 목록과 CSS에서 읽은 역할 목록이 같다. 개수는 20 이상이다.
- **입력을 왜 그렇게 골랐나.** 설정 파일을 `import`하지 않고 글자로 읽는다. 설정을 실행하면 Tailwind 플러그인까지 불러온다. 20이라는 수는 계획 4.2절의 "스무 개 남짓"에서 온 것으로 추정한다.
- **두 줄의 관계.** PR-2의 독립 검토는 개수만 보는 것으로는 부족하고 두 목록이 같은지 봐야 한다고 지적했다. 이 파일은 PR-1 커밋부터 두 줄을 함께 갖고 있다. 개수 줄(`:88`)은 목록 비교(`:89`)가 있으면 따로 잡는 것이 거의 없다. 두 목록이 둘 다 비면 목록 비교는 통과하므로, 그때만 개수 줄이 잡는다.

### `$mode: $foreground / $background 은 $minimum:1 이상` (`:92-99`)

- **왜 있나.** 색 값을 고친 사람이 한 모드만 보고 넘어가는 것을 막는다. 밝은 바탕용 빨강 `#da1e28`은 흰 바탕에서 5.00:1이지만 짙은 바탕에서는 3.62:1이다(계획 4.5절의 잰 값).
- **무엇을 확인하나.** 짝 61개를 두 모드에서 계산해 122번 확인한다(D3 홈 전에는 59개, 118번. `rise`/`rise-soft`, `fall`/`fall-soft`가 늘었다). `it.each`는 배열의 항목마다 테스트를 하나씩 만든다. 이름의 `$mode` 자리에 값이 들어가므로 실패하면 `dark: rise / surface 은 4.5:1 이상`처럼 어느 짝인지 보인다.
- **`toBeDefined` 두 줄.** 짝 목록에 없는 역할 이름을 적으면 "undefined의 light를 읽을 수 없다"가 아니라 `--이름`이 없다는 말로 떨어진다.

### `--%s 은 다크 값과 같다` (`:102-106`)

- **왜 있나.** `light-dark()`를 모르는 브라우저는 대체 블록의 값만 쓴다. 역할의 다크 값을 고치고 대체 블록을 잊으면 그 브라우저에서만 옛 색이 나온다. 그런 브라우저로 화면을 볼 일이 드물어 눈으로는 잡기 어렵다.
- **무엇을 확인하나.** 역할 28개마다 대체 블록의 값이 `light-dark()`의 둘째 값과 같다. 대체 블록에 줄이 없으면 `undefined`라서 떨어진다.

## 망가뜨려 본 결과

- 구현 에이전트가 `--red-60`을 대비가 낮은 값으로 바꾸고 `npm test`를 돌렸다. 종료 코드 1로 실패했다. 값을 되돌렸다(PR 기록 `design-d1-tokens-2026-12-30.md` 5절). 어느 줄이 떨어졌는지는 기록에 없다. `--red-60`은 `--rise`의 라이트 값이므로 `light: rise / ...` 줄들이었을 것으로 추정한다.
- 목록 비교와 대체 값 테스트를 일부러 떨어뜨려 본 기록은 없다. 이 둘은 아직 "떨어지는 것을 본 적 없는 테스트"다. (아래 D3 홈의 줄에서 대체 값 테스트는 떨어뜨려 보았다. 목록 비교는 아직이다.)
- D3 홈(2027-01-01, 커밋 `c3b768f`)에서 두 가지를 해 보았다. `--red-5`(`rise-soft`의 라이트 값)를 `#f9d5d5`로 바꾸자 `light: rise / rise-soft 은 4.5:1 이상` 하나가 3.95로 떨어졌다. 대체 블록의 `--fall-soft`를 `var(--blue-10)`으로 바꾸자 `--fall-soft 은 다크 값과 같다` 하나가 떨어졌다. 둘 다 되돌렸다.
- PR-2에서 이 파일의 테스트가 떨어진 기록은 없다. 같은 `npm test`에서 `palette.test.js`가 한 번 떨어졌다(그 문서의 "망가뜨려 본 결과").
- PR-2의 독립 검토가 테마 스위치에서 고른 칸과 바닥의 대비(`surface-raised`와 `surface-inset`: 라이트 1.10, 다크 1.22)를 지적했다. 이 테스트는 그 짝을 보지 않는다. 바탕과 바탕의 짝은 목록에 없다. 고친 방법은 테스트가 아니라 테두리 링이다(`components/ThemeSwitch.jsx:39`). 링의 색 `border-strong`과 `surface-inset`의 짝은 목록에 있다(`:74`).

## 배운 것

- 색의 읽기 기준은 계산할 수 있다. 화면을 띄우지 않고 파일만 읽어도 확인된다.
- 테스트가 CSS를 정규식으로 읽으면 CSS를 적는 모양이 약속이 된다. 역할 줄은 `light-dark(var(--a), var(--b));`, 바탕 값은 `#rrggbb`여야 한다.
- 돌 것이 없는 `it.each`는 통과한다. 그래서 "읽은 개수가 0이 아니다"를 따로 확인해야 한다.
- 빨강과 파랑은 서로의 대비가 1.11이다(라이트와 다크 모두. 같은 식으로 잰 값). 이 테스트는 각각이 바탕과 구별되는지만 본다. 둘이 서로 구별되는지는 부호와 화살표가 맡는다(계획 4.5절).

## 빈틈과 다음에 할 일

- 짝의 목록은 손으로 적는다. 화면이 목록에 없는 짝을 쓰기 시작해도 이 테스트는 모른다. 쓰지 않기로 한 짝 둘(`surface-overlay` 위의 `text-subtle`은 다크 4.26, `surface-overlay` 위의 `border-strong`은 다크 2.92)이 그렇다. `palette.test.js`도 모른다. 둘 다 역할 이름이라 통과한다. 막으려면 화면 코드에서 한 요소에 함께 적힌 글자 역할과 바탕 역할을 읽는 검사가 필요하다. 정해진 PR은 없다.
- `style`로 변수를 직접 읽는 자리(`App.jsx:71-77`의 알림창)의 짝 `text` / `surface-overlay`는 목록에 있다(`:54`). 그런 자리가 늘면 손으로 맞춰야 한다.
- `prose` 묶음(`index.css:142-164`)이 쓰는 짝도 손으로 맞춘다. 리포트 본문은 `surface-inset` 위에 그려지고(`components/ReportCard.jsx:86`), 묶인 글자 역할은 `text`, `text-muted`, `link`다. 셋 다 `surface-inset`과의 짝이 목록에 있다(`:52`, `:60`, `:62`).
- 투명도를 계산하지 않는다. `border-accent/30`이나 `bg-surface/50`처럼 섞인 색은 보지 않는다.
- `border`(보통 테두리)와 `--shadow-color`는 보지 않는다.
- 브라우저가 실제로 그 색을 그리는지는 보지 않는다. `light-dark()`가 Firefox와 WebKit에서 같은 값을 내는지는 확인하지 못했다.
- 화면에 그려진 글자의 대비는 axe 같은 도구가 본다(계획 4.7절). 아직 돌리지 않았다.
- 다음에 할 일(정해진 PR은 없다): 목록 비교와 대체 값 테스트를 일부러 떨어뜨려 보고 결과를 이 문서에 적는다.
