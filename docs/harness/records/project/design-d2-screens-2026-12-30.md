# 디자인 PR-2 학습 기록: 화면을 역할 색으로 옮기고 두 모드를 연다 (2026-12-30)

브랜치 `pr-design-d2/screens`. 기준은 PR-1(`pr-design-d1/tokens`, 코드 `0a18cdd`와 문서 `fc2ef82`, 기록은 `design-d1-tokens-2026-12-30.md`)이다. 커밋은 셋이다.

| 커밋 | 담은 것 |
|---|---|
| `914c10c` | 테마 저장소, 모드 스위치, 공용 요소(`components/ui/`), Pretendard, `index.css`의 바탕 규칙과 `prose` 묶음, `index.html`의 `lang="ko"`와 첫 스크립트. 파일 14개 |
| `8e7550e` | 모든 화면을 역할 색으로 옮겼다. 라이트 모드가 열린다. 검증 스킬의 문서 둘. 파일 22개 |
| `1a32e9d` | `palette.test.js`. 파일 1개 |

방향 계획서는 `docs/harness/records/project/design-refresh-plan-2026-12-29.md`이고, 아래에서 "계획 4.3절"처럼 가리킨다. 셋을 합쳐 바뀐 파일은 37개, 더한 줄 809, 뺀 줄 527이다(`git diff --stat fc2ef82 1a32e9d`).

## 1. 문제

- PR-1이 역할 색을 정의했지만 화면은 여전히 `bg-slate-800` 같은 색 이름을 직접 썼다. 라이트 모드를 켜면 바탕만 밝아지고 화면은 짙은 채로 남는다(계획 4.3절 6번의 근거).
- 모드를 고르는 장치가 없었다.
- 같은 모양을 화면마다 따로 적었다. 예: 로그인 단추의 클래스가 `Header.jsx`와 `Paywall.jsx`에 따로 있었다(3절의 전 코드).
- `index.html`의 `lang`이 `en`, 제목이 `frontend`였다.
- 리포트 본문에 `prose-invert`(다크용 색)가 항상 켜져 있었다(`origin/main`의 `ReportCard.jsx`, 계획 4.6절).

## 2. 계획과 달라진 것

계획 5절과 4.4절은 이렇게 나눴다. D1과 D2는 다크의 모습을 그대로 두고 옮기기만 한다. 모습은 D3에서 화면별 PR 여러 개로, 화면마다 설계서를 쓰고 바꾼다.

실제로는 모습의 변경을 한 번에 구현하고 PR 둘로 나눴다.

| | 계획 | 실제 |
|---|---|---|
| 다크의 값 | D1, D2에서 slate 그대로. D3에서 고친다 | 처음부터 새 회색 |
| 글꼴(Pretendard) | D3 | PR-2 |
| 라이트 모드와 "기기 설정 따르기" | D2의 마지막 PR | PR-2 |
| 나누는 단위 | 화면별 PR 여러 개 | 토큰(PR-1, 보이는 변화 없음)과 화면(PR-2, 보이는 변화 전부) |
| 화면별 설계서 | 있다 | 없다 |

- 결정: 사용자, 2026-12-30. "추천안대로 진행해주세요… localhost에 띄워서 볼 수 있게", 이어서 "PR 단위로 나누어 검토 받고 올려주세요".
- 화면을 PR 하나로 묶은 이유: 다크의 값이 바뀌었다. 화면을 나눠 병합하면 옛 slate 화면과 새 회색 화면이 나란히 보인다.
- 대가: PR이 크다(37개 파일). 계획 4.7절의 "옮기기 전과 후의 다크 스크린샷이 같은지 비교"를 쓸 수 없다. 모습이 일부러 바뀌었기 때문이다. 그래서 동작이 그대로인지는 독립 검토가 코드를 읽어 확인했다(5절).

## 3. 선택지와 선택

### 3.1 모드를 정하는 방법

| 선택지 | 판단 | 근거 |
|---|---|---|
| **`<html>`의 `data-theme`과 `color-scheme`. 선택은 시스템, 라이트, 다크** | **골랐다** | 계획 4.3절 2번, 4번 |
| 기기 설정만 따른다 | 고르지 않았다. 사용자가 고를 수 없다 | 계획 4.3절 선택지 표 |
| 선택을 서버에 저장한다 | 하지 않았다. DB 스키마를 바꿔야 한다 | 계획 4.3절 선택지 표 |

- "시스템"이면 `data-theme`을 지운다. `:root`의 `color-scheme: light dark`(`index.css:54`)가 기기 설정을 따른다. 스크립트가 필요 없다(계획 4.3절 3번의 근거).
- 고른 것만 `localStorage`(브라우저가 사이트마다 두는 저장소)에 적는다. `<head>`의 짧은 스크립트가 첫 그림 전에 `data-theme`을 정한다(`index.html:9-18`, 계획 4.3절 4번).
- 대가: 기기마다 따로 정해야 한다. `light-dark()`를 모르는 브라우저에서는 다크만 나온다.

### 3.2 같은 모양을 모으는 방법

| 선택지 | 판단 |
|---|---|
| **작은 공용 요소(`components/ui/`)와 클래스 문자열을 만드는 함수(`styles.js`)** | **골랐다** |
| 화면마다 역할 클래스를 그대로 적는다 | 고르지 않았다. 단추 하나의 모양을 고치려면 여러 파일을 고쳐야 한다 |
| 요소 라이브러리를 들인다 | 고르지 않았다. 계획 4.8절이 새 도구를 줄이는 쪽이다 |

- `Link`처럼 `<button>`이 아닌 것도 단추 모양이어야 한다. 그래서 요소(`Button`)와 함께 클래스만 돌려주는 함수(`buttonClass`)를 두었다(`styles.js:20-21`).
- 가격 변화는 `PriceChange` 한 곳에서 그린다(계획 4.5절 "가격 변화를 그리는 것을 한 곳으로 모은다").
- 대가: 화면의 모양을 알려면 파일 둘을 봐야 한다. 설명은 `docs/study/code/components-ui.md`.

### 3.3 글꼴

Pretendard를 npm 패키지 `pretendard`(SIL OFL 1.1)로 앱에 함께 싣는다(계획 4.6절 "다른 서버에서 받아 오지 않는다"). 글자를 여러 조각으로 나눈 CSS(`pretendardvariable-dynamic-subset.css`)를 쓴다(`main.jsx:3`).

- 대가: 빌드 결과에 woff2 조각 92개, 합쳐 2,957,724바이트가 더해진다. 브라우저는 그 화면에 필요한 조각만 받는다. 화면 하나에서 실제로 받는 양은 재지 않았다.
- 계획 4.6절은 "가장 가벼운 방법"을 재고 정하라고 적는다. 다른 방법과 견주어 재지는 않았다.

### 3.4 다시 색을 직접 적는 것을 막는 방법

`palette.test.js`를 더했다(계획 4.7절의 "화면 코드에 색 이름을 직접 쓰면 떨어지는 검사"). ESLint 규칙으로 쓰는 길도 있지만 Vitest가 이미 있어 파일 하나로 끝났다(이 비교는 추정이다. 견주어 본 기록은 없다). 설명은 `docs/study/tests/palette.test.md`.

## 4. 바꾼 코드

### 4.1 화면의 색 클래스 (예: `components/Header.jsx`)

전:

```jsx
<Link
  to="/login"
  className="rounded-md bg-emerald-500 px-3 py-1 text-sm font-medium text-slate-900 transition-colors hover:bg-emerald-400"
>
```

후:

```jsx
<Link to="/login" className={buttonClass({ size: "sm" })}>
```

이유: 색이 역할 이름(`bg-accent`, `text-on-accent`)으로 한 곳(`styles.js:7`)에 있다. 모드가 바뀌면 값만 바뀐다.

### 4.2 가격의 방향 (`utils/formatters.js`)

전:

```js
if (num > 0) return { text: `▲ ${absText}`, className: "text-red-500" };
if (num < 0) return { text: `▼ ${absText}`, className: "text-blue-500" };
return { text: `0.00%`, className: "text-slate-400" };
```

후:

```js
if (num > 0) return { text: `▲ ${absText}`, direction: "rise" };
if (num < 0) return { text: `▼ ${absText}`, direction: "fall" };
return { text: `0.00%`, direction: "flat" };
```

| 줄 | 이유 |
|---|---|
| `className` → `direction` | 서식 함수가 색을 알지 않는다. 색은 `PriceChange`가 정한다(`PriceChange.jsx:1-5`) |
| `num > 0`, `num < 0` 그대로 | 부호를 정하는 조건은 바꾸지 않았다. 독립 검토가 확인했다 |
| `▲`, `▼` 그대로 | 색만으로 알리지 않는다(계획 4.5절, WCAG 1.4.1) |

### 4.3 모드 (`index.html`, `index.css`)

전 (`index.html`):

```html
<html lang="en">
    <title>frontend</title>
```

후:

```html
<html lang="ko">
    <meta name="color-scheme" content="light dark" />
    <title>AI Invest</title>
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

| 줄 | 이유 |
|---|---|
| `lang="ko"` | 한글 화면이다. PR-1에서 넣었다가 화면이 달라져 이 PR로 옮겼다(PR-1 기록 5절) |
| `<meta name="color-scheme">` | 스타일이 오기 전에 브라우저가 두 모드를 안다(계획 4.3절 4번) |
| `<script>` | React가 뜨기 전에 `data-theme`을 정한다. 없으면 라이트를 고른 사용자가 다크 기기에서 짙은 화면을 잠깐 본다(계획 4.3절 4번의 web.dev 인용) |
| `"light"`, `"dark"`만 받는다 | 저장된 값이 다른 글자면 무시하고 기기 설정을 따른다 |
| `try`/`catch` | 저장소를 읽지 못하는 브라우저 설정에서도 화면이 떠야 한다 |

전 (`index.css`):

```css
    @apply bg-slate-900 text-slate-50 m-0 p-0;
```

후:

```css
  color-scheme: light dark;
```

```css
    @apply m-0 bg-bg p-0 text-text antialiased;
```

이유: `:root`의 `color-scheme: light dark`가 "저장된 선택이 없으면 기기 설정"을 만든다. PR-1에는 이 줄이 없었다.

### 4.4 리포트 본문 (`components/ReportCard.jsx`)

전:

```jsx
className="prose prose-invert prose-slate max-w-none
prose-headings:font-bold prose-headings:text-slate-100
prose-a:text-emerald-400 prose-strong:text-slate-200 prose-ul:pl-4"
```

후:

```jsx
<div className="prose max-w-none break-words prose-headings:font-bold prose-ul:pl-4">
```

이유: `prose`의 색 변수를 역할 변수에 묶었다(`index.css:142-164`). `prose-invert`가 필요 없다(계획 4.6절). `kbd`의 색과 그림자도 묶었다. 빠뜨리면 그 둘은 고정된 기본값으로 남는다(같은 절).

### 4.5 로그인 (`pages/Login.jsx`)

전:

```jsx
      try {
        setErrorMessage("");
        setIsGoogleReady(false);
```

```jsx
          theme: "filled_black",
```

```jsx
  }, [login, navigate]);
```

후:

```jsx
      try {
        setIsGoogleReady(false);
```

```jsx
          theme: resolvedTheme === "dark" ? "filled_black" : "outline",
```

```jsx
  }, [login, navigate, resolvedTheme]);
```

| 줄 | 이유 |
|---|---|
| `theme: resolvedTheme === ...` | 구글 로그인 단추는 구글이 그린다. 모드에 맞는 모양을 넘긴다 |
| 의존 배열에 `resolvedTheme` | 모드가 바뀌면 단추를 다시 그린다 |
| `setErrorMessage("")`를 뺐다 | 독립 검토의 지적이다. 위 줄 때문에 모드를 바꾸면 이 블록이 다시 돈다. 그대로 두면 화면에 떠 있던 로그인 오류가 지워진다 |

### 4.6 검증 스킬의 문서 둘

전 (`.claude/skills/verify-ai-invest/features/notifications.md`):

```bash
T='div.rounded-lg:has-text("Telegram 수신")'
```

후:

```bash
T='role=group[name="Telegram 알림"]'
```

이유: 요소를 모양 클래스로 찾으면 모양을 고칠 때마다 검증이 깨진다. 역할과 이름으로 찾는다(계획 4.7절의 D9). 그러려고 화면에 `role="group"`과 `aria-label`을 붙였다(`MyPage.jsx`의 알림 칸, `AssetDetail.jsx`의 댓글). `features/comments.md`도 같은 식으로 `role=article[name="verify_pro의 댓글"]`로 바꿨다.

## 5. 독립 검토가 바꾼 것

작성자의 결론을 넘기지 않은 새 에이전트가 검토했다. 판정은 "고친 뒤 승인"이다. 동작이 뒤로 간 곳은 찾지 못했다. 확인한 것: 핸들러(누르면 도는 함수), 조건, 한글 문구가 그대로다. 이미 있던 접근성 이름도 그대로다. 새 이름은 셋을 더했다. 마이페이지의 알림 칸 둘(`role="group"`에 `aria-label="Telegram 알림"`, `"Google Mail 알림"`, `MyPage.jsx:389`, `:448`)과 댓글 하나하나(`<Card as="article">`에 `aria-label`이 `닉네임의 댓글`, `AssetDetail.jsx:531-534`)다. 검증 스킬이 이 이름으로 요소를 찾는다(4.6절). `Button`은 `type="button"`이 기본이고 폼을 보내는 단추 둘(`ChatbotPanel.jsx:108`, `AssetDetail.jsx:507`)은 `type="submit"`을 적었다. `formatChangeBadge`의 부호 판단이 그대로다.

| 지적 | 고친 것 |
|---|---|
| 테스트가 CI에서 돌지 않는다 | `ci.yml`에 `npm test` (PR-1에 넣었다) |
| 모드를 바꾸면 로그인 오류가 지워진다 | `Login.jsx`에서 `setErrorMessage("")`를 뺐다(4.5절) |
| 탭 둘이 서로 다른 모드가 된다 | `themeStore.js:55-60`이 `storage` 이벤트를 듣는다 |
| `light-dark()`를 모르는 브라우저에서 스위치가 눌려도 아무 일이 없다 | `ThemeSwitch.jsx:15`가 그때 자신을 그리지 않는다 |
| 스위치에서 고른 칸이 잘 안 보인다. 칸과 바닥의 대비가 라이트 1.10, 다크 1.22였다 | 고른 칸에 테두리 링을 둘렀다(`ThemeSwitch.jsx:39`) |
| 대비 테스트가 역할 개수를 "20 이상"으로만 본다 | 설정 파일의 역할 목록이 CSS의 목록과 같은지 본다(`tokens.contrast.test.js:89`). 이 줄은 PR-1 커밋에 들어 있고, 이 PR은 그 파일을 고치지 않는다. "20 이상" 줄(`:88`)도 남아 있다 |
| 색을 다시 직접 적는 것을 막는 장치가 없다 | `palette.test.js` |

## 6. 검증 결과

| 명령 | 결과 |
|---|---|
| `npm run lint` | 오류 없음 |
| `npm test` | 185개 통과. 파일 둘: 대비 145, 색 이름 40 |
| `npm run build` | 성공. CSS 88.80 kB, JS 515.36 kB |

JS가 500 kB를 넘는다는 빌드 경고는 이 PR 전부터 있었다.

**스크린샷.** 일회용 앱(SQLite, 시연 자료, LLM 꺼짐)에서 화면과 사용자 종류의 조합 16가지를 두 모드, 너비 1280과 390으로 찍었다. 64장이다. 너비 390에서 가로로 넘치는 화면은 없었다. Chromium만 돌렸다.

**일부러 실패시킨 경우.** 따로 꾸민 것이 아니라 실제로 한 번 떨어졌다. `themeStore.js`에 새로 쓴 줄에 `light-dark(#000, #fff)`가 있었고, 색 이름 테스트의 `#` 색 검사가 잡았다. `light-dark(black, white)`로 고쳤다(`themeStore.js:70`).

**하지 않은 확인.**

- axe(접근성 자동 검사 도구)로 화면을 돌리지 않았다. 계획 4.7절은 D2의 마지막 PR에서 하라고 적는다.
- Firefox와 WebKit에서 보지 않았다.
- 구글 로그인 단추가 두 모드에서 어떻게 그려지는지 보지 못했다. 로컬에 클라이언트 ID가 없다.
- 토스 결제 창이 모드를 따르는지 보지 못했다.
- 배포 서버가 인라인 스크립트(HTML 안에 바로 적은 스크립트)를 막는 보안 머리(CSP)를 보내는지 확인하지 못했다(계획 4.3절 "확인하지 못한 것").

## 7. 결과: 보이는 변화

사용자가 병합 전에 화면에서 볼 것들이다.

1. 다크가 slate의 푸른 기 대신 중립에 가까운 차가운 회색이다. 카드가 화면 바탕보다 밝다(계획 4.4절 "위에 놓인 면일수록 밝게").
2. 워드마크("AI Invest")와 자산 제목의 그라데이션이 없어졌다.
3. cyan, pink, 그리고 amber의 대부분이 없어졌다.
4. 요금제 배지: FREE는 중립, PLUS는 옅은 초록, PRO는 꽉 찬 초록이다(`PlanBadge.jsx:3-7`).
5. 홈의 지수 카드에서 이름이 가격 위의 작은 이름표가 되었다.
6. 묶음 화면의 제목이 `h2`에서 `h1`이 되었다.
7. 리포트 잠금 덮개가 그 구역의 제목을 더는 어둡게 덮지 않는다.
8. 마이페이지의 검색이 아이콘이 안에 들어간 입력 칸 하나가 되었다.
9. 마이페이지에 "화면 테마" 줄이 생겼다(`MyPage.jsx:363-366`). 머리줄에도 아이콘 셋짜리 스위치가 있다.
10. 로그인 화면이 화면 높이 전체를 차지하는 상자를 더는 강제하지 않는다.
11. 저장된 선택이 없으면 기기 설정을 따른다. 기기가 라이트면 라이트로 뜬다.
12. 글꼴이 Pretendard다.

## 8. 배운 개념

- **첫 그림 전의 스크립트.** `<head>`의 스크립트는 화면이 그려지기 전에 돈다. 그때 `data-theme`을 정해야 깜빡임이 없다(계획 4.3절 4번).
- **`storage` 이벤트.** 한 탭이 `localStorage`를 바꾸면 같은 사이트의 **다른** 탭들이 받는 알림이다. 바꾼 탭 자신은 받지 않는다.
- **`matchMedia`.** 기기의 설정(여기서는 다크인지)을 스크립트에서 읽고 바뀔 때 알림을 받는 브라우저 함수다.
- **`type="button"`.** `<form>` 안의 `<button>`은 `type`을 적지 않으면 폼을 보낸다. 공용 단추의 기본값을 `button`으로 두고, 보내는 단추만 `submit`을 적는다.
- **색 이름이 아니라 역할로 찾기.** 검증 스크립트가 `div.rounded-lg`로 요소를 찾으면 모양을 고칠 때마다 깨진다. `role`과 이름으로 찾으면 접근성도 함께 좋아진다(계획 4.7절 "대가").
- **대비 1.10.** 고른 칸과 바닥의 밝기가 거의 같으면 색만으로는 고른 것이 보이지 않는다. 테두리를 더해 모양으로 알린다.

## 9. 남긴 것

| 하지 않은 것 | 상태 |
|---|---|
| axe 검사, Firefox·WebKit 확인, 구글 단추, 토스 창, CSP | 6절. 넘길 PR은 정해지지 않았다 |
| 쓰이지 않는 파일의 삭제: `pages/NotificationsSettings.jsx`, `components/ProtectedRoute.jsx`, `App.css`, `assets/*`, `public/icons.svg` | 지우지 않았다(계획 4.9절의 일). 앞의 둘은 색 이름 테스트에서 이름으로 뺐다(`palette.test.js:8`). 나머지는 `.js`, `.jsx`가 아니라서 그 테스트가 읽지 않는다 |
| 홈에서 0%가 오름으로 보이는 버그(`Home.jsx`의 `change_pct >= 0`) | 일부러 건드리지 않았다. 동작의 수정이라 따로 PR을 내고 실패하는 테스트를 먼저 쓴다(계획 4.5절) |
| 기준에 못 미치는 짝 둘: `surface-overlay` 위의 `text-subtle`(다크 4.26), `surface-overlay` 위의 `border-strong`(다크 2.92) | 어느 화면도 쓰지 않는다. 대비 테스트의 짝 목록에도 없다. 누가 쓰기 시작하면 테스트가 막지 못한다 |
| 너비 390에서 떠 있는 챗봇 단추가 오른쪽 끝의 조작 요소를 가린다 | 위치는 `main`과 같다. 고치지 않았다 |
| 화면별 설계서 | 쓰지 않았다(2절) |
| 화면 하나가 받는 글꼴의 양 | 재지 않았다 |
