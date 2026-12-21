# 세션을 어떻게 나눌 것인가 (2026-12-21)

- 상태: 사용자가 골랐다(아래 4절).
- 조사: Claude Code 공식 문서(code.claude.com/docs)를 2026-12-21에 가져와 읽었다. Anthropic 엔지니어링 글 두 편은 요약을 거쳐 가져와서 문장이 원문과 다를 수 있다. pstack 0.15.46은 설치된 파일을 읽었다.

## 1. 문제

사용자는 계획, 구현, 검증을 각각 새 세션에 넘기는 방식을 생각했고, 그 이해가 맞는지 근거로 확인해 달라고 했다.

## 2. 조사한 사실

| 주제 | 문장 | 출처 |
|---|---|---|
| 언제 비우나 | "`/clear` between unrelated tasks, so the next task doesn't keep paying for the previous one's history." | best-practices |
| 왜 | "a focused context gets you better answers and costs less." | best-practices |
| 검토는 따로 | "A fresh reviewer does help, because it hasn't seen your reasoning, which is a different thing from delegating." | best-practices |
| 맡긴다고 나아지지 않음 | "Handing the same task to a subagent doesn't make the answer any better." | best-practices |
| 서브에이전트 | "Each subagent starts with a fresh, isolated context window." / "each subagent spends tokens of its own while it runs." | sub-agents |
| 긴 세션의 비용 | "Claude Code sends your full conversation with every request." | costs |
| 세션 사이 | "CLAUDE.md files and auto memory carry knowledge across sessions." | memory |
| 순차 작업 | "For sequential tasks, same-file edits, or work with many dependencies, a single session or subagents are more effective." | agent-teams |
| 압축 뒤 남는 것 | 루트 `CLAUDE.md`, 경로 조건 없는 규칙, 메모리, 계획 모드의 계획은 디스크에서 다시 읽는다. 대화, 경로 조건이 붙은 규칙, 하위 폴더의 `CLAUDE.md`는 요약될 수 있다 | context-window |

문서에 없는 것: 계획·구현·검증을 각각 새 세션으로 나누라는 권고, 품질이 떨어지는 맥락 크기의 숫자, 인계 메모의 형식. 자동 압축 시점의 숫자는 가져오지 못했다.

pstack: 계획 플레이북은 계획서만 쓰고 멈춘다(`multi-phase-plan`). 기능 플레이북은 주 세션이 설계를 쥐고 구현을 서브에이전트에 맡긴다("the gain is review separation"). 심사하는 에이전트는 쓴 에이전트가 아니다(`docs/guide/06-verify-and-ship.md`). 기본은 새 서브에이전트다(`poteto-mode/SKILL.md`). 세션을 새로 여는 것은 중단과 재개에서만 다룬다(`pause-safely`, `session-pickup`).

## 3. 선택지

| | 가. 단계마다 새 세션 | 나. 주 세션 하나 + 새 에이전트 | 다. 작업 줄기마다 세션 + 그 안에서 나 |
|---|---|---|---|
| 맥락 분리 | 가장 강함 | 검토·구현은 분리, 주 세션은 쌓임 | 줄기 사이는 분리 |
| 넘기는 비용 | 매번 인계 메모. 빠뜨리면 사라짐 | 지시문에 담음 | 줄기나 PR이 끝날 때만 |
| 공식 문서 | 권고 없음 | 검토 분리는 권고 | "관계없는 작업 사이에서 비운다"와 일치 |

## 4. 선택과 이유

사용자가 **다**를 골랐고, 구현을 새 에이전트에 맡기는 것으로 바꿨다(그전에는 주 세션이 직접 구현했다).

- 계획 → 구현 → 검증은 이어지는 작업이다. 문서가 비우라는 것은 관계없는 작업 사이다.
- 검토의 독립성은 새 에이전트로 얻는다.
- 주 세션이 무거워지는 것은 PR이 끝날 때 인계 메모를 남기고 새로 여는 것으로 푼다.

## 5. 대가

- 구현을 맡기면 토큰이 더 든다.
- 지시문에 담지 않은 맥락은 에이전트에 없다. 그래서 승인된 설계서가 먼저 있어야 한다.
- 에이전트의 보고는 검증이 아니다. 주 세션이 diff를 읽고 실제로 돌려 확인한다.

## 6. 하네스가 바뀔 때

pstack은 지금의 주 하네스이고 사용자는 나중에 바꿀 수 있다고 했다. 이 문서의 결정은 역할(주 세션, 새 에이전트, 인계 메모)로 적었다. pstack의 이름은 `.claude/rules/pstack-workflow.md`에만 둔다. 하네스를 바꾸면 그 파일만 고친다.
