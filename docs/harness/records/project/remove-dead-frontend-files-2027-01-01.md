# 쓰이지 않는 프론트 파일 일곱 개 삭제 (2027-01-01)

## 문제

`frontend/` 아래 파일 일곱 개를 어디서도 쓰지 않았다.

| 파일 | 크기 | 쓰이지 않은 이유 |
|---|---|---|
| `src/pages/NotificationsSettings.jsx` | 323줄 | `App.jsx`의 어떤 `<Route>`에도 없다. `/settings/notifications`는 `MyPage`를 그린다 |
| `src/components/ProtectedRoute.jsx` | 16줄 | import하는 곳이 없다 |
| `src/App.css` | 184줄 | `main.jsx`는 `index.css`만 import한다. Vite 템플릿에 딸려 온 파일이다 |
| `src/assets/hero.png`, `react.svg`, `vite.svg` | 44,919 / 4,126 / 8,710바이트 | import하는 곳이 없다. Vite 템플릿에 딸려 온 파일이다 |
| `public/icons.svg` | 5,055바이트 | `index.html`은 `/favicon.svg`만 가리킨다 |

앞의 여섯 개는 `FUNCTION_LEVEL_ANALYSIS.md`의 F-13이 죽은 코드로 적었고, `issue-remediation-plan-2026-12-19.md`의 PR-8이 승인 뒤 지울 후보로 두었다. `public/icons.svg`는 그 목록에 없었고 이번에 같이 확인했다.

남겨 두면 생기는 일은 셋이다.

- 코드를 읽는 사람이 쓰이는 곳을 찾게 된다.
- Tailwind가 `src/**/*.jsx`를 훑기 때문에 `NotificationsSettings.jsx`에만 있는 클래스가 CSS에 들어간다.
- `public/`의 파일은 쓰이지 않아도 `dist/`로 복사되어 배포된다.

## 선택지

1. 그대로 둔다.
2. 일곱 개를 지운다.
3. `NotificationsSettings.jsx`만 남겨 알림 종류 설정 화면의 재료로 쓴다.

## 선택과 이유

2번을 골랐다. 소유자가 2027-01-01에 삭제를 승인했다.

3번을 고르지 않은 이유: 이 파일은 옛 Telegram 계약을 쓴다. `chat_id` 없이 `{}`를 보내서 422가 난다(`API_REFERENCE.md`가 적어 둔 내용). 채널 연결, 검증, 해제 화면은 2026-06-04에 `MyPage.jsx`로 옮겨졌다. 필요하면 git 기록에서 꺼낼 수 있다.

문서는 지운 파일을 지금 있는 것처럼 적은 곳만 고쳤다.

| 문서 | 고친 것 |
|---|---|
| `docs/architecture/API_REFERENCE.md` | 31, 40, 41번의 프론트 호출처를 "없음"으로. 34번의 옛 호출 설명 삭제 |
| `docs/architecture/PROJECT_GUIDE.md` | 라우트 표와 컴포넌트 표에서 지운 파일을 뺐다. #35에서 지운 `PriceCard`, `TickerChips`, `SparklineChart`도 같은 줄에 남아 있어 함께 뺐다 |
| `docs/architecture/CODE_UNDERSTANDING.md` | 컴포넌트 목록에서 `ProtectedRoute`와, #35에서 지운 `SparklineChart`, `TickerChips`를 뺐다 |
| `docs/architecture/FUNCTION_LEVEL_ANALYSIS.md` | 해당 줄에 "2027-01-01 삭제"를 덧붙였다. 분석 내용과 줄 수는 그대로 두었다 |
| `docs/harness/feature-index.md`, `docs/harness/features/favorite-asset-notifications.md` | 파일 목록에서 빼고, "삭제는 별도 승인 대상" 문장 뒤에 지웠다고 적었다 |

날짜가 붙은 기록(`docs/harness/records/**`, `*_2026-12-19.md` 등)은 그때의 사실이라 고치지 않았다.

## 대가

- `GET /api/notifications/preferences`, `GET /api/notifications/history`, `POST /api/notifications/test`를 부르는 프론트 코드가 하나도 없게 됐다. 전에도 라우트가 없어 실제로 나가지 않던 호출이다. 백엔드 경로는 이 PR에서 건드리지 않았다.
- 알림 이력과 테스트 발송 화면을 다시 만들 때 참고할 코드는 git 기록에만 남는다.
- `ui/Button.jsx`도 import하는 곳이 없지만 이번 승인 범위가 아니라 남겼다.

## 검증

삭제 전에 저장소 전체(`docs/` 제외)에서 `NotificationsSettings`, `ProtectedRoute`, `App.css`, `hero.png`, `react.svg`, `vite.svg`, `icons.svg`를 `git grep`으로 찾았다. 걸린 것은 지울 두 파일 안의 자기 정의 3줄뿐이었다. 백엔드, `.claude/skills`, `.github`, vite·tailwind·eslint 설정, `index.html`에는 없었다.

삭제 전후에 `cd frontend && npm run lint && npm run build`를 돌렸다. 둘 다 종료 코드 0이다. `main`의 `package.json`에는 `test` 스크립트가 없어 `npm test`는 돌리지 않았다.

| 빌드 결과물 | 삭제 전 | 삭제 후 |
|---|---|---|
| CSS | 39.23 kB (gzip 7.36 kB) | 38.83 kB (gzip 7.31 kB) |
| JS | 516.94 kB (gzip 161.23 kB) | 516.94 kB (gzip 161.23 kB) |
| `dist/icons.svg` | 5,055바이트 | 없음 |

JS가 그대로인 것은 지운 파일이 번들에 들어간 적이 없어서다. CSS는 0.40 kB 줄었다.

병합 전인 브랜치 `pr-design-d2/screens`의 `frontend/src/palette.test.js`는 `NOT_MIGRATED`에 `pages/NotificationsSettings.jsx`와 `components/ProtectedRoute.jsx`를 적어 두었다. 이 목록은 검사할 파일에서 빼는 데만 쓰인다. 두 파일이 없어도 테스트는 통과한다고 읽었다. 그 브랜치에서 두 파일을 뺀 검사 대상은 39개이고 테스트가 요구하는 것은 20개 초과다. 실제로 돌려 보지는 않았다. 두 브랜치가 합쳐진 뒤 `NOT_MIGRATED`는 빈 배열로 줄일 수 있다.
