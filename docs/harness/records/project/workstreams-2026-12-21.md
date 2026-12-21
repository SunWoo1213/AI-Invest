# 작업 줄기와 세션 인계 (2026-12-21)

- 계기(사용자 지시, 2026-12-21): "세션마다 큰 뿌리의 작업들은 별개로 두고 진행시키고 싶습니다." 프론트엔드는 `frontend-design` 스킬을 쓰는 다음 세션으로 넘긴다.
- 쓰는 법: 새 세션을 열고 해당 줄기의 "시작 문구"를 붙여 넣는다. 세션은 "먼저 읽을 문서"부터 읽는다.
- 순서의 기준은 `improvement-roadmap-2026-12-21.md` **8.3절**이다(독립 검토 반영).

## 1. 줄기

| 줄기 | 범위 | 먼저 읽을 문서 | 상태 |
|---|---|---|---|
| A. 하네스·기록 | 지침 문서, 스킬, CI, 문제 해결 기록(`docs/troubleshooting/`), 로드맵 개정 | `pr-harness-plan-2026-12-21.md` 10절 | 진행 중. PR-A·PR-B 병합, PR-C 남음 |
| B. 백엔드 정확성 | PR-8a 코드 삭제, PR-1 시세(+Vitest 순수 함수), PR-2 알림·결제·인증, PR-3·3b 챗봇·커뮤니티 | `issue-remediation-plan-2026-12-19.md` 4절 | 시작 전 |
| C. AI 리포트 | **PR-MODEL(gpt-4o-mini가 2027-01-14 종료)**, PR-4 0단계 CLI, PR-OBS(실행 기록, Langfuse 클라우드 무료), PR-4 게이트(+관계표), PR-FORMAT 리포트 양식(일반인 대상), RAG | `improvement-roadmap-2026-12-21.md` 8절, `report-format-research-2026-12-21.md` | 시작 전 |
| D. 프론트엔드·UI/UX | PR-6 상태·오류 처리, 해지 UI, 가격 차트, UI/UX 개선, 알림함 화면 | 아래 3절 | 시작 전 |
| E. 알림 | PR-7 발송 동시성, PR-9 가격·뉴스 알림(스냅숏을 사용자 단위로), PR-10 알림함 API | `issue-remediation-plan-2026-12-19.md` PR-7, 스킬 `verify-notification-delivery` | 시작 전 |
| F. 보안·구조·인프라 | PR-11 refresh 토큰·rate limit(PR-6 바로 뒤), PR-8b 테이블 정리, PR-12 API·워커 분리·뉴스 저장, AWS 배포 | `docs/architecture/ARCHITECTURE_DECISION_2026-12-19.md` | 시작 전 |

## 2. 줄기 사이의 규칙

- 한 세션은 한 줄기만 구현한다. 다른 줄기의 일이 나오면 이 문서에 적고 넘긴다.
- 두 세션을 동시에 돌리면 작업 폴더를 따로 둔다(`git worktree add ../AI-Invest-<줄기> -b <브랜치>`). 한 폴더에서 두 세션이 브랜치를 바꾸면 서로의 변경을 덮는다.
- 공통 규칙은 `CLAUDE.md`에 있다: 계획서 → 독립 검토 → 보고 → 구현, PR 단위, `.env` 금지.
- 같은 파일을 두 줄기가 고치는 곳:

| 파일 | 줄기 | 순서 |
|---|---|---|
| `frontend/src/pages/Home.jsx`, `CategoryView.jsx`, `AssetDetail.jsx`, `components/MarketSnapshot.jsx` | B(PR-1의 환율 숨김 수정), D(PR-6) | B의 PR-1이 먼저. D는 PR-1 병합 뒤의 `main`에서 시작한다 |
| `frontend/src/components/ReportCard.jsx` | C(PR-5a·5b 배지), D | C가 계약(응답 필드)을 정한 뒤 D가 화면을 만든다 |
| `backend/app/services/notification_service.py` | B(PR-2), E(PR-7) | PR-2가 먼저 |

## 3. 줄기 D: 프론트엔드·UI/UX 세션

### 시작 문구 (새 세션에 붙여 넣는다)

```
AI-Invest의 프론트엔드·UI/UX 줄기를 진행합니다.
docs/harness/records/project/workstreams-2026-12-21.md 3절을 읽고 그 순서대로 시작해 주세요.
디자인과 사용감을 정할 때는 frontend-design 스킬을 사용해 주세요.
```

### 먼저 읽을 문서

1. `CLAUDE.md`
2. 이 문서
3. `docs/architecture/UIUX_RECOMMENDATIONS_2026-12-19.md` (UI/UX 추천 목록)
4. `issue-remediation-plan-2026-12-19.md`의 PR-6 (171행부터), PR-5a, PR-5b
5. `docs/architecture/FEATURE_AUDIT_2026-12-19.md`의 프론트 항목

### 할 일 (순서)

| 순서 | 일 | 비고 |
|---|---|---|
| 1 | 지금 화면을 본다. `verify-ai-invest`로 띄워 주요 화면(홈, 카테고리, 자산 상세, 요금제, 마이페이지, 로그인)의 스크린샷과 접근성 스냅샷을 뜬다 | 바꾸기 전의 기준. 증거 경로를 기록에 남긴다 |
| 2 | `frontend-design` 스킬로 디자인 방향을 정한다. 방향, 타이포그래피, 색, 간격의 기준을 문서로 쓴다 | 화면마다 따로 정하지 않게 먼저 기준을 둔다. 독자는 투자를 잘 모르는 일반인이다 |
| 3 | 계획서를 쓰고 독립 검토를 받는다 | `UIUX_RECOMMENDATIONS`의 항목 중 무엇을 하고 무엇을 안 하는지와 이유 |
| 4 | (취소) Vitest는 줄기 B의 PR-1이 넣는다. 이 줄기는 PR-1 병합 뒤 그 설정 위에서 테스트를 더한다 | 로드맵 8.2-16 |
| 5 | PR-6: 상태·오류 처리 | 동작 수정이다. 디자인 변경과 같은 PR에 섞지 않는다 |
| 6 | 디자인 PR들: 화면 단위로 나눈다. 구독 해지 UI, 자산 상세 가격 차트(recharts), 알림함 화면 | 화면마다 전/후 스크린샷을 PR에 붙인다 |

### 이 줄기의 규칙

- 동작을 고치는 PR과 모양을 바꾸는 PR을 나눈다. 섞으면 회귀가 어디서 났는지 알 수 없다.
- 화면을 바꾸면 `.claude/skills/verify-ai-invest/features/*.md`의 여정을 같은 PR에서 고치고 돌린다. 버튼 이름과 문구로 요소를 찾기 때문에 문구를 바꾸면 여정이 깨진다.
- 리포트 화면의 문구·구성은 줄기 C의 "리포트 양식" 결정을 따른다. D가 먼저 정하지 않는다.
- 백엔드 응답 계약을 바꿔야 하면 D에서 바꾸지 않고 해당 줄기(B 또는 C)에 넘긴다.
- pstack에는 디자인 스킬이 없다. `frontend-design`은 Anthropic 공식 플러그인이다(2026-12-21 설치, user 범위).

### 아직 정해지지 않은 것

- 줄기 B의 PR-1이 프론트 4곳을 먼저 고친다. D의 5·6번은 PR-1 병합 뒤에 시작한다. 1~3번은 지금 시작해도 겹치지 않는다.
- 리포트 양식(일반인 대상) 조사 결과가 나오면 `ReportCard`의 구성이 바뀔 수 있다.
