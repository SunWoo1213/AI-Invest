# 하네스 방침 삭제 (2026-12-19)

## 목적

사용자 요청: 프로젝트를 고도화하는 출발점으로, 이 저장소에 설정해 둔 하네스 방침과 명령을 없앤다.

## 삭제한 것

- `AGENTS.md` (운영 규칙 단일 소스)
- 폴더별 `DEVELOPMENT_DIRECTION.md` 17개 (루트, `backend/`, `frontend/` 하위)
- `.claude/commands/` 4개 (`/harness-plan`, `/harness-implement`, `/harness-verify`, `/feature-doc`)
- `.claude/agents/` 2개, `.codex/agents/` 2개 (`harness-doc-writer`, `harness-verifier`)
- `scripts/check_env_var_doc_sync.py` (문서 동기화 검사기, CI·테스트에서 부르지 않음)
- `docs/harness/feature-documentation-guide.md` (위 규칙을 전제로 한 문서화 절차)

## 바꾼 것

- `CLAUDE.md`: `@AGENTS.md` 가져오기와 하네스 절차를 빼고, 스택·명령·`.env` 금지만 남긴 최소판.
- `docs/architecture/CODE_UNDERSTANDING.md`: `AGENTS.md` 링크와 "작업 시 지킬 규칙"(§7), "유지보수 규칙"(§8)을 지웠다. 변경 기록 절은 §7이 됐다.
- `docs/harness/feature-index.md`: 진입점 안내를 지우고 삭제 사실을 적었다.
- 코드 주석 3곳(`core/config.py`, `services/chat_llm.py`, `services/chat_grounding.py`)의 `AGENTS.md` 절 번호 참조를 뺐다. 규칙 내용(사용자·챗봇은 저장된 리포트만 읽는다)은 주석에 그대로 남겼다. 동작 변화는 없다.

## 남긴 것 (사용자 선택)

- `.claude/settings.json`: `.env` 읽기 차단, `rm`·`git reset --hard`·`git push` 확인 요청.
- `docs/harness/` 기능 문서와 변경 기록: 참고 이력. 그 안의 `AGENTS.md`·`DEVELOPMENT_DIRECTION.md` 언급은 고치지 않았다.
- `docs/deliverables/`, `docs/architecture/ARCHITECTURE.md` 등 산출물 문서의 언급도 그대로 둔다.
- 상위 `Portfolio/CLAUDE.md`는 이 저장소 밖이라 건드리지 않았다.

## 검증

- 백엔드 테스트(주석만 바뀜): 아래 실행 결과 참조.
- 되돌리기: 모두 git 추적 파일이라 `git restore --staged --worktree <경로>` 또는 이전 커밋에서 복원할 수 있다.
