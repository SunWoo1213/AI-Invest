# `frontend/src/components/ui/` 의 공용 요소와 `components/ThemeSwitch.jsx`

이 문서는 파일 일곱 개(`ui/styles.js`, `ui/Button.jsx`, `ui/Card.jsx`, `ui/Badge.jsx`, `ui/Notice.jsx`, `ui/PriceChange.jsx`, `ThemeSwitch.jsx`)를 함께 다룬다. 가장 긴 것이 50줄로 작고, 한 PR에서 함께 썼고, 목적이 하나(같은 모양을 한 곳에 적는다)이기 때문이다.

## 한 줄 요약

단추, 카드, 배지, 알림 상자, 가격 변화, 입력 칸의 모양을 한 곳에 적고 화면이 불러 쓴다. 이 파일들이 없으면 단추 하나의 색을 고칠 때 화면 파일마다 같은 클래스 문자열을 찾아 고쳐야 한다.

## 생긴 계기

- 방향 계획서 `docs/harness/records/project/design-refresh-plan-2026-12-29.md` 4.5절("가격 변화를 그리는 것을 한 곳으로 모은다"), 4.9절("`ui/Button.jsx`는 지우지 않고 새 공용 버튼으로 다시 쓴다").
- PR 기록: `docs/harness/records/project/design-d2-screens-2026-12-30.md` 3.2절.
- 그 전에는 같은 모양이 화면마다 따로 있었다. 로그인 단추가 `Header.jsx`에서는 `rounded-md bg-emerald-500 px-3 py-1 ...`, `Paywall.jsx`에서는 `rounded-xl bg-emerald-500 px-5 py-3 ...`였다(`git show origin/main:frontend/src/components/Header.jsx`, `...Paywall.jsx`).
- 색 역할의 설명: `docs/study/code/frontend-tokens.md`.

## 구성 요소

아래 클래스의 `bg-accent`, `text-text-muted` 같은 이름은 색 역할이다. 모드가 바뀌면 값만 바뀐다.

### 1. `ui/styles.js`: 클래스 문자열을 만드는 함수와 상수

```js
const BUTTON_VARIANTS = {
  primary: `border border-transparent bg-accent text-on-accent hover:bg-accent-hover ${BUTTON_DISABLED}`,
  secondary: `border border-border bg-surface-raised text-text hover:border-border-strong ${BUTTON_DISABLED}`,
  ghost: "text-text-muted enabled:hover:bg-surface-raised enabled:hover:text-text disabled:text-text-subtle",
  danger: `border border-border bg-surface-raised text-text-muted hover:border-danger hover:text-danger ${BUTTON_DISABLED}`,
};

export const buttonClass = ({ variant = "primary", size = "md", className = "" } = {}) =>
  `${BUTTON_BASE} ${BUTTON_VARIANTS[variant]} ${BUTTON_SIZES[size]} ${className}`.trim();
```

**무엇을 하나.** 종류(`variant`)와 크기(`size`)를 받아 클래스 문자열 하나를 돌려준다. `({ ... } = {})`는 인자를 주지 않아도 기본값으로 도는 구조 분해다. `buttonClass()`만 불러도 된다.

같은 방식으로 `cardClass`(`:29-30`), `inputClass`(`:44-45`)가 있다. 글자 모양의 상수 넷(`PAGE_TITLE`, `SECTION_TITLE`, `CARD_TITLE`, `PAGE_STATUS`)과 누를 수 있는 카드의 `CARD_INTERACTIVE`도 여기 있다.

**왜 이렇게 썼나.**

- 요소가 아니라 **문자열**을 내보낸다. 단추 모양이어야 하는 것이 늘 `<button>`은 아니다. `react-router-dom`의 `<Link>`(누르면 화면을 옮기는 요소)도 단추 모양으로 그린다. 예: `Header.jsx:63`의 `<Link to="/login" className={buttonClass({ size: "sm" })}>`.
- `primary`의 테두리가 `border-transparent`다. 테두리가 있는 `secondary`와 나란히 놓였을 때 높이가 같게 하려는 것으로 추정한다. 이유를 적은 기록은 찾지 못했다.
- `ghost`만 `enabled:hover:`를 쓴다. `ghost`는 꺼진 상태(`disabled`)의 바탕을 따로 정하지 않으므로, 꺼진 단추에 마우스를 올렸을 때 바탕이 바뀌지 않게 한다. 나머지 셋은 `BUTTON_DISABLED`가 꺼진 상태의 색을 덮는다. 추정이다.
- `cardClass`는 테두리색을 `className`과 따로 `borderClass`로 받는다. Tailwind에서 같은 속성의 클래스 둘(`border-border`와 `border-accent`)이 함께 있으면 어느 쪽이 이길지는 적은 순서가 아니라 만들어진 CSS의 순서가 정한다. 그래서 테두리색은 하나만 들어가게 자리를 따로 두었다. 추정이다. 쓰는 곳은 둘이다(`Pricing.jsx:127`, `ReportCard.jsx:56`).
- `inputClass`의 `on`은 입력 칸이 놓이는 바탕이다. `surface`(카드) 위면 칸을 `bg-surface-inset`으로, `inset` 칸 위면 `bg-surface`로 채운다. 칸이 바탕과 같은 색이 되지 않게 한다(`:39-42`).

**버린 대안.**

| 대안 | 버린 이유 |
|---|---|
| 화면마다 역할 클래스를 그대로 적는다 | 같은 문자열이 여러 파일에 생긴다(위의 로그인 단추) |
| `Button`에 `as` 속성을 두어 `Link`도 그리게 한다 | 고르지 않았다. 함수 하나로 충분했다(추정. 견주어 본 기록은 없다) |
| 요소 라이브러리를 들인다 | 계획 4.8절이 새 도구를 줄이는 쪽이다 |

**함정.**

- 없는 `variant`를 넘기면 `BUTTON_VARIANTS[variant]`가 `undefined`라서 클래스 문자열에 `undefined`라는 글자가 들어간다. 오류는 나지 않고 색 없는 단추가 그려진다.
- `className`으로 모양을 덮어쓰려 하지 않는다(위의 Tailwind 순서). `className`은 자리와 여백(`mt-3`, `flex-1`)에 쓴다.
- 이 파일은 요소가 아닌 값을 내보내므로 `.js`다. 요소 파일에서 함수와 상수를 함께 내보내면 `eslint-plugin-react-refresh`(`frontend/eslint.config.js:4`)가 경고할 수 있다. 그래서 나눈 것으로 추정한다. 합쳐서 돌려 보지는 않았다.

### 2. `ui/Button.jsx`

```jsx
export default function Button({ variant = "primary", size = "md", className = "", type = "button", ...rest }) {
  return <button type={type} className={buttonClass({ variant, size, className })} {...rest} />;
}
```

**무엇을 하나.** `<button>`에 `buttonClass`를 붙인다. `...rest`는 나머지 속성(`onClick`, `disabled`, `children` 등)을 그대로 넘긴다.

**왜 이렇게 썼나.** `type`의 기본값이 `"button"`이다. `<form>` 안의 `<button>`은 `type`을 적지 않으면 폼을 보낸다. 폼을 보내는 단추 둘만 `type="submit"`을 적는다(`ChatbotPanel.jsx:108`, `AssetDetail.jsx:507`). 독립 검토가 이 둘을 확인했다.

**예전과 다른 점.** `origin/main`의 `Button.jsx`는 `isLoading` 속성과 돌아가는 그림, `w-full`, `bg-blue-600`을 가졌다. 계획 4.9절은 이 파일을 "쓰이지 않는 것" 가운데 다시 쓸 것으로 적는다. 새 `Button`에는 `isLoading`이 없다.

### 3. `ui/Card.jsx`

```jsx
export default function Card({ as = "div", variant = "surface", borderClass, className = "", ...rest }) {
  const Tag = as;
  return <Tag className={cardClass({ variant, borderClass, className })} {...rest} />;
}
```

**무엇을 하나.** `as`로 받은 태그(`div`, `section` 등)에 카드 모양을 붙인다. JSX에서 요소 이름이 변수면 대문자로 시작해야 해서 `Tag`에 옮겨 담는다.

| `variant` | 모양 | 쓰임 |
|---|---|---|
| `surface` | `bg-surface`, 옅은 그림자 | 보통 카드 |
| `inset` | `bg-surface-inset`, 그림자 없음 | 카드 안의 칸 |
| `overlay` | `bg-surface-overlay`, 큰 그림자 | 떠 있는 창(잠금 덮개 등) |

**왜 이렇게 썼나.** 셋은 `frontend-tokens.md`의 바탕 역할에 하나씩 맞는다. 다크에서 위에 놓인 면일수록 밝다는 규칙(계획 4.4절)을 화면 코드가 외우지 않고 `variant` 이름으로 고른다.

**함정.** `borderClass`에 `undefined`를 넘기면 기본값(`border-border`)이 쓰인다. `null`을 넘기면 기본값이 쓰이지 않고 `null`이라는 글자가 들어간다. `Pricing.jsx:127`은 그래서 `isCurrent ? "border-accent" : undefined`로 적는다.

### 4. `ui/Badge.jsx`, `ui/Notice.jsx`

```jsx
const BADGE_TONES = {
  neutral: "border-border bg-surface-inset text-text-muted",
  accent: "border-accent/30 bg-accent-soft text-accent",
  solid: "border-accent bg-accent text-on-accent",
  success: "border-success/30 bg-success-soft text-success",
  warning: "border-warning/30 bg-warning-soft text-warning",
};
```

**무엇을 하나.** `Badge`는 작은 알약 모양의 이름표, `Notice`는 한두 줄의 알림 상자다. `tone`으로 색 묶음을 고른다.

**왜 이렇게 썼나.**

- 글자색과 바탕색의 짝이 모두 대비 테스트의 목록에 있다. 예: `text-accent`와 `bg-accent-soft`(`tokens.contrast.test.js:63`), `text-on-accent`와 `bg-accent`(`:64`). 새 `tone`을 더하면 그 짝도 테스트에 더한다.
- `Notice`의 글자는 `tone`과 상관없이 `text-text`다. 경고 상자의 글을 경고색으로 쓰지 않는다. 색은 바탕과 테두리로만 알린다. 이유를 적은 기록은 찾지 못했다. 긴 글의 읽기를 위한 것으로 추정한다.
- 요금제 배지가 이 `tone`을 쓴다. FREE는 `neutral`, PLUS는 `accent`, PRO는 `solid`다(`PlanBadge.jsx:3-7`).

**함정.** `border-accent/30`은 투명도가 섞인 색이다. 대비 테스트는 섞인 색을 계산하지 않는다.

### 5. `ui/PriceChange.jsx`

```jsx
const DIRECTION_CLASS = {
  rise: "text-rise",
  fall: "text-fall",
  flat: "text-flat",
};

export default function PriceChange({ as = "span", direction = "flat", className = "", children }) {
  const Tag = as;
  return (
    <Tag className={`whitespace-nowrap tabular-nums ${DIRECTION_CLASS[direction] || DIRECTION_CLASS.flat} ${className}`.trim()}>
```

**무엇을 하나.** 방향(`rise`, `fall`, `flat`)을 받아 색을 정하고 받은 글자를 그린다.

**왜 이렇게 썼나.**

- 가격의 색을 정하는 곳이 여기 하나다(계획 4.5절). 예전에는 서식 함수 `formatChangeBadge`가 `text-red-500` 같은 클래스를 돌려줬다. 지금은 `direction`만 돌려준다. 방향은 `changeDirection`이 정한다(`utils/formatters.js:43-56`, 설명은 `utils-formatters.md`).
- `tabular-nums`는 숫자의 너비를 같게 하는 글꼴 설정이다. 목록에서 숫자의 자리가 세로로 맞는다. `whitespace-nowrap`은 `▲ 1.23%`가 두 줄로 갈리지 않게 한다.
- 모르는 방향이 오면 `flat`으로 그린다(`|| DIRECTION_CLASS.flat`).

**함정.**

- 이 요소는 부호나 화살표를 **붙이지 않는다**. 받은 글자를 그대로 그린다. `▲`, `▼`는 `formatChangeBadge`가, `+`, `-`는 `formatPercent`가 붙인다. 색만으로 알리지 않는다는 규칙(계획 4.5절, WCAG 1.4.1)은 부르는 쪽이 글자를 넘겨야 지켜진다.
- 빨강과 파랑은 서로의 대비가 1.11이다(대비 테스트와 같은 식을 `node`로 돌려 잰 값). 흑백으로 보면 구별되지 않으므로 부호가 꼭 있어야 한다.
- 홈의 카드는 방향을 `data.change_pct >= 0`으로 정한다(`Home.jsx:76-77`). 0%가 오름으로 보인다. 이 PR은 일부러 고치지 않았다(PR 기록 9절).

### 6. `ThemeSwitch.jsx`

```jsx
if (!supportsThemeSwitch) return null;

return (
  <div role="group" aria-label="화면 테마" className="...">
    {OPTIONS.map((option) => {
      ...
      <button
        type="button"
        aria-pressed={selected}
        aria-label={showLabels ? undefined : label}
        title={`${label} 테마`}
        onClick={() => setChoice(value)}
```

**무엇을 하나.** 시스템, 라이트, 다크 단추 셋을 그린다. 누르면 `themeStore`의 `setChoice`를 부른다. 스토어의 설명은 `docs/study/code/store-themeStore.md`.

**왜 이렇게 썼나.**

- 선택이 셋이다(계획 4.3절 4번, 4.1절의 Yahoo Finance 인용).
- `role="group"`과 `aria-label`은 화면 낭독기(화면을 소리로 읽어 주는 도구)에 "이 셋이 한 묶음이고 이름은 화면 테마"라고 알린다. `aria-pressed`는 눌린 단추인지를 알린다.
- `showLabels`가 거짓이면 아이콘만 보인다(머리줄). 그때는 단추에 보이는 글자가 없으므로 `aria-label`로 이름을 준다. 참이면 글자가 보이므로 `aria-label`을 주지 않는다(마이페이지).
- 첫 줄: 브라우저가 `light-dark()`를 모르면 그리지 않는다. 그 브라우저는 항상 다크라서 눌러도 아무 일이 없다. 독립 검토의 지적이다.
- 고른 칸에 `ring-1 ring-border-strong`(가는 테두리 링)이 있다. 독립 검토의 지적이다. 고른 칸(`surface-raised`)과 바닥(`surface-inset`)의 대비가 라이트 1.10, 다크 1.22였다. 밝기만으로는 고른 칸이 보이지 않는다.

**버린 대안.** 눌러서 다음 모드로 넘기는 단추 하나. 지금 무엇이 골라졌는지와 다른 선택이 무엇인지가 한눈에 보이지 않는다(추정. 견주어 본 기록은 없다).

**함정.** `const Icon = option.Icon;`처럼 대문자 변수에 옮겨 담아야 `<Icon />`으로 그릴 수 있다.

## 쓰는 곳

`grep -rn "import.*ui/" frontend/src`로 확인했다.

| 파일 | 쓰는 것 |
|---|---|
| `components/Header.jsx` | `Badge`, `Button`, `buttonClass`, `ThemeSwitch` |
| `components/ChatbotPanel.jsx` | `Button`, `Notice`, `buttonClass`, `inputClass` |
| `components/Paywall.jsx` | `buttonClass`, `cardClass` |
| `components/PlanBadge.jsx` | `Badge` |
| `components/ReportCard.jsx` | `Badge`, `Card` |
| `pages/Home.jsx`, `CategoryView.jsx`, `MarketSnapshot.jsx` | `Card`(스냅샷 제외), `PriceChange`, `cardClass`, 글자 상수 |
| `pages/AssetDetail.jsx` | 여섯 가지 모두 |
| `pages/MyPage.jsx` | `Button`, `Card`, `Notice`, `ThemeSwitch`, `styles.js`의 함수 셋 |
| `pages/Pricing.jsx`, `Login.jsx`, `BillingSuccess.jsx`, `BillingCancel.jsx`, `TossBillingAuth.jsx` | `Card`와 그 밖 |

## 바뀐 역사

- PR-2 (2026-12-30, 커밋 `914c10c`): `Card`, `Badge`, `Notice`, `PriceChange`, `styles.js`, `ThemeSwitch`가 이 커밋에서 처음 생겼다. `Button.jsx`는 다시 썼다(2절). 독립 검토 뒤에 `ThemeSwitch`에 더한 `supportsThemeSwitch` 확인과 고른 칸의 링도 같은 커밋에 들어 있다.
- PR-2 (커밋 `8e7550e`): 화면들이 이 요소들을 쓰기 시작했다(위 "쓰는 곳").
- PR-2 (커밋 `1a32e9d`): `palette.test.js`가 이 파일들도 검사한다.

## 알려진 한계

- 테스트가 없다. 확인은 일회용 앱의 스크린샷 64장(화면과 사용자 조합 16가지, 두 모드, 너비 1280과 390)과 독립 검토의 코드 읽기에 기댄다.
- axe(접근성 자동 검사 도구)를 돌리지 않았다. `ThemeSwitch`의 접근성 이름과 상태가 낭독기에서 어떻게 읽히는지 확인하지 못했다.
- 없는 `variant`나 `tone`을 넘겨도 오류가 나지 않는다(1절 함정). 이 저장소는 타입 검사를 쓰지 않는다.
- `Button`에 불러오는 중 표시가 없다.
- Chromium에서만 확인했다.

## 고칠 때 볼 것

- 단추, 카드, 입력 칸의 색을 고칠 때: `styles.js` 한 곳. 화면 파일은 고치지 않는다.
- `tone`이나 `variant`를 더할 때: 그 글자색과 바탕색의 짝을 `tokens.contrast.test.js`의 목록에 더한다. 더하지 않으면 대비가 모자라도 테스트가 모른다.
- 이 파일들에 `slate-800` 같은 색 이름이나 `#` 색을 적으면 `palette.test.js`가 떨어진다.
- 지우면 안 되는 줄: `Button`의 `type = "button"`. 지우면 폼 안의 모든 `Button`이 폼을 보낸다.
- 지우면 안 되는 줄: `ThemeSwitch`의 `aria-label={showLabels ? undefined : label}`. 지우면 머리줄의 아이콘 단추에 이름이 없어진다.
- 지우면 안 되는 줄: `ThemeSwitch`의 `role="group"`과 `aria-label="화면 테마"`. 검증 스킬이 요소를 역할과 이름으로 찾는 쪽으로 옮겼다(`.claude/skills/verify-ai-invest/features/notifications.md`의 `role=group[...]`). 이 스위치를 찾는 검증 단계가 있는지는 확인하지 않았다.

## 검수할 때 볼 것

- 화면 파일에 `rounded-lg border ... bg-...`가 길게 적힌 새 줄이 생겼나? 공용 요소로 그릴 수 있는지 묻는다.
- 가격 변화를 `PriceChange` 밖에서 `text-rise`로 직접 그리지 않나?
- `PriceChange`에 넘기는 글자에 부호나 화살표가 있나?
- `<form>` 안의 새 단추가 `type`을 맞게 가졌나?
- 아이콘만 있는 단추에 `aria-label`이 있나?
- 새 `tone`의 짝이 대비 테스트에 들어갔나?

## 스스로 답해 볼 질문

1. `<Link>`를 단추 모양으로 그리려면 `Button`과 `buttonClass` 가운데 무엇을 쓰나? 왜 `Button`으로는 안 되나?
2. `Button`의 `type` 기본값을 지우고 댓글 폼(`AssetDetail.jsx:492`의 `<form>`) 안에 `<Button>취소</Button>`을 더하면, 그 단추를 눌렀을 때 무슨 일이 생기나?
3. `<Card className="border-accent">`와 `<Card borderClass="border-accent">`는 왜 결과가 다를 수 있나?
4. `PriceChange`에 `direction="rise"`와 글자 `1.23%`만 넘기면 어떤 사용자가 방향을 알 수 없나?
5. `ThemeSwitch`의 고른 칸에서 링을 빼면 라이트 모드에서 무엇이 달라지나? 숫자로 답해 본다.
