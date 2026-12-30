# CLAUDE.md

AI 투자 리포트 웹앱. FastAPI + async SQLAlchemy + PostgreSQL 백엔드(`backend/`), React + Vite 프론트(`frontend/`), LangGraph 리포트 파이프라인(`backend/app/services/graph/`).

## 명령

명령의 기준은 `.github/workflows/ci.yml`이다. 아래는 같은 것을 로컬에서 도는 방법이다.

| 일 | 명령 (해당 폴더에서) |
|---|---|
| 백엔드 준비 | `cd backend && pip install -r requirements.txt -r requirements-dev.txt` (Python은 `backend/.python-version`의 3.12. 3.13도 CI에서 검사한다) |
| 백엔드 테스트 | `pytest` (환경변수가 필요 없다. `tests/conftest.py`가 더미 설정을 주고 `.env`를 읽지 않게 한다) |
| 백엔드 린트 | `ruff check .` (규칙은 `backend/ruff.toml`) |
| 프론트 | `cd frontend && npm ci && npm run lint && npm test && npm run build` (Node는 `frontend/.nvmrc`) |
| 실제 앱으로 확인 | 스킬 `verify-ai-invest` (일회용 SQLite, LLM·외부 발송 꺼짐) |
| 알림 발송 모델 검사 | 스킬 `verify-notification-delivery` (발송 코드를 건드렸을 때) |

Postgres가 필요한 검사(`alembic upgrade head`, `alembic check`, `pytest -m postgres`)는 CI의 `backend-postgres` 작업이 돈다. 로컬에서 돌리려면 아래 금지 2번을 지킨다.

## 금지

1. `.env`, `.env.example`과 비밀값(API 키, DB 비밀번호, JWT secret)을 읽거나 출력하거나 커밋하지 않는다.
2. `alembic`, `uvicorn`처럼 앱 설정을 읽는 명령을 `DATABASE_URL` 없이 실행하지 않는다. 설정은 저장소 루트 `.env`를 읽고, 그 값은 운영 DB일 수 있다. 일회용 DB의 `DATABASE_URL`을 명시하고 `AI_INVEST_SKIP_DOTENV=1`을 둔다.
3. 사용자 요청이나 챗봇이 AI 리포트 생성을 일으키게 하지 않는다. 생성은 스케줄러만 한다.
4. 파일 삭제, DB·볼륨 삭제, `git reset --hard`, 넓은 `git checkout`은 승인 없이 하지 않는다.

## 일하는 순서

PR 단위로 일한다. 흐름과 용어는 [`docs/process/PR_GUIDE.md`](docs/process/PR_GUIDE.md), 스킬을 쓰는 자리는 [`.claude/rules/pstack-workflow.md`](.claude/rules/pstack-workflow.md)에 있다.

1. 계획서를 쓴다(`docs/harness/records/project/`). 독립 검토를 받고 수정 사항을 사용자에게 보고한 뒤 구현한다.
2. 버그 수정은 실패하는 테스트를 먼저 쓴다. 수정 전 실패, 수정 후 통과를 기록한다.
3. `Settings`에 필드를 더하거나 지우면 `.claude/skills/verify-ai-invest/scripts/hermetic.py`에 규칙을 맞춘다. 맞추지 않으면 `test_verify_skill_contract.py`가 실패한다.
4. 숫자(테스트 개수, 비용, 시간)는 잰 것만 쓴다. 확인하지 못한 것은 추정이라고 적는다.
5. 기록은 문제 → 선택지 → 선택과 이유 → 대가 → 검증 순서로 남긴다.

## 문서 지도

| 알고 싶은 것 | 파일 |
|---|---|
| 리포트 파이프라인의 단계 순서 | `docs/harness/records/project/report-pipeline-rebuild-plan-2026-12-22.md` 8절. 단계마다 설계서를 따로 쓴다(단계 1은 `stage1-foundation-design-2026-12-22.md`) |
| 리포트 밖의 PR 순서와 계획 | `docs/harness/records/project/issue-remediation-plan-2026-12-19.md`, 개정안 `improvement-roadmap-2026-12-21.md`. 리포트와 시세 수집에 대해서는 위 계획이 앞선다(두 문서 첫머리의 2026-12-22 개정 표) |
| 구조와 데이터 흐름 | `docs/architecture/CODE_UNDERSTANDING.md` |
| 아키텍처 결정 (배포는 AWS) | `docs/architecture/ARCHITECTURE_DECISION_2026-12-19.md` |
| 지난 오류 사례 | `docs/harness/error-casebook-2026-06-03.md` |

`docs/study/`는 코드와 테스트를 "왜 이렇게 썼나"로 설명하는 학습 자료다. **사용자가 명령할 때만 읽는다.** 코드나 테스트를 바꾼 PR은 해당 문서를 쓰거나 고친다(형식은 `docs/study/README.md`). 커밋 메시지 본문에는 문제, 고른 방법과 이유, 확인한 방법을 적는다.
