# AI-Invest에서 pstack을 쓰는 자리 (2026-12-20)

pstack 스킬은 모델이 `Skill` 도구로 부를 수 없다. `ls -d ~/.claude/plugins/cache/cursor-plugins/pstack/*/ | sort -V | tail -1`로 찾은 폴더의 `skills/<이름>/SKILL.md`를 읽고 따른다(개인 설정 `~/.claude/rules/pstack-usage.md`에 더 자세한 사용법이 있다). 리포트 파이프라인의 단계 순서는 `docs/harness/records/project/report-pipeline-rebuild-plan-2026-12-22.md` 8절이고, 단계마다 설계서를 따로 쓴다(단계 1은 `stage1-foundation-design-2026-12-22.md`). 리포트 밖의 일은 `issue-remediation-plan-2026-12-19.md` 4-3절과 `improvement-roadmap-2026-12-21.md` 8.3절의 순서를 따른다.

PR 하나의 흐름과 스킬:

| 순서 | 하는 일 | pstack |
|---|---|---|
| 1 | 단계 계획서 작성. 열린 질문은 먼저 돌려 본다 | poteto-mode `multi-phase-plan` / `prototype` 플레이북 |
| 2 | 계획 독립 검토 → 사용자 보고 (사용자 지시) | 내 결론을 넘기지 않은 `pstack:poteto-agent`. 논쟁적인 설계면 `interrogate` |
| 3 | 구현. 주 세션이 직접 쓰지 않고 새 에이전트에 맡긴다(2026-12-21 사용자 결정). 넘기는 것: 승인된 설계서 경로, 고칠 파일, 성공 기준. 돌아온 diff는 주 세션이 읽고 검증한다 | 재구축 계획의 단계: 새로 만드는 단계(2~6, 7b)는 `feature` + `architect`. 옮기기·빼기·지우기(1-B~1-D, 7a, 7c)는 `refactoring` + `blast-radius`. 예전 계획의 PR: 버그 수정 PR(1, 2, 3): `bug-fix` 플레이북 + `tdd`. 기능 PR(4~6, 9~11): `feature` + `architect`. 삭제·분리 PR(0, 8, 12): `refactoring` + `blast-radius`. 예전 PR-4(리포트 게이트)는 재구축 계획이 대신한다(그 계획 1절 18번) |
| 4 | 검증 | 프로젝트 스킬 `verify-ai-invest`(실제 앱), 알림 발송 코드를 건드리면 `verify-notification-delivery` → 모델이 코드와 어긋나면 `maintain-formal-verification-skill` |
| 5 | 리뷰 | `interrogate`로 diff 검토, 그 전에 `no-comments` |
| 6 | 기록·커밋·PR | 학습 기록과 커밋 메시지는 `technical-writing` + `unslop`. PR은 `opening-a-pr` 플레이북 |
| 7 | 설명 | 사용자에게 설명할 때 `teach`, 더 쉽게는 `bro` |

- 화면 디자인이나 사용감을 바꾸는 PR(PR-6, 알림함, 차트, 재구축 계획 단계 2·4·7b의 화면)은 `frontend-design` 스킬(Anthropic 공식 플러그인, pstack 아님)로 방향을 잡고 `verify-ai-invest`의 스크린샷으로 확인한다. pstack에는 디자인 스킬이 없다.
- 측정한 숫자(메모리, 응답 시간, 비용)를 문서에 넣기 전에는 `benchmark-checklist`.
- 같은 지적이 두 번 나오면 `correct`로 테스트·CI에 넣는다.
- 세션은 작업 줄기마다 하나를 쓰고, 그 안에서 조사·구현·검토를 새 에이전트에 맡긴다. 계획·구현·검증을 단계마다 새 세션으로 나누지 않는다. PR 하나가 끝나면 `pause-safely` 플레이북의 형식(의도, 진행, 확인된 것, 현재 상태, 다음 할 일, 주의점)으로 인계 메모를 남긴다. 근거와 비교한 선택지는 `docs/harness/records/project/session-management-2026-12-21.md`.
