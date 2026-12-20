# PR-CI 기록: CI를 넓혀 현재 통과 상태를 잠그다

- 날짜: 2026-12-20
- 브랜치: `pr-ci/github-actions`
- 계획: `pr-ci-plan-2026-12-20.md` (독립 검토 15건 반영)
- 상태: **GitHub 러너에서 확인 완료.** PR #1

## 1. 문제

- CI는 백엔드 pytest 하나뿐이었다(SQLite, Python 3.13). 프론트 lint·build, Postgres, 마이그레이션은 아무도 자동으로 검사하지 않았다.
- 앱은 스키마 부트스트랩이 실패해도 경고만 남기고 뜬다(`app/main.py`의 `prepare_database_on_startup`). "앱이 떴다"는 스키마가 맞다는 증거가 아니다.
- 테스트 3건은 셸에 `ENVIRONMENT`나 `ENABLE_AI_REPORT_GENERATION`이 설정돼 있으면 실패했다. 같은 코드가 사람 환경에 따라 다른 결과를 냈다.

## 2. 선택지와 선택

| 결정 | 선택지 | 선택 | 이유 | 대가 |
|---|---|---|---|---|
| 워크플로 구성 | 파일 여러 개 / `ci.yml` 하나 | 하나, 작업 4개 | 트리거·권한·동시 실행 설정이 한 곳에 있다 | 배지 주소 변경 |
| Python | 3.13 유지 / 3.12 고정 / 매트릭스 | 3.12 기준 + pytest만 3.12·3.13 | 배포는 AWS, 측정한 이미지가 3.12. 3.13은 로컬 venv. 매트릭스는 병렬이고 공개 저장소라 무료 | 작업 하나 추가 |
| Postgres에서 돌릴 것 | 전체 pytest 재실행 / 스키마 검사 | 스키마 검사 + Postgres 전용 테스트 자리 | 테스트가 전부 SQLite 엔진을 직접 만든다. 주소만 바꿔 다시 돌리면 같은 테스트가 돈다(검토자가 실제로 확인) | Postgres 전용 테스트는 지금 1개뿐 |
| Postgres 테스트가 없을 때 | 항상 skip / CI에서는 실패 | 로컬 skip, CI 실패 | 변수 이름 오타 하나로 검사가 조용히 사라지고 초록이 되는 것을 막는다 | — |
| 백엔드 정적 검사 | 없음 / 전체 ruff / 최소 세트 | 최소 세트(`E9,F63,F7,F82`) | 코드 수정 없이 통과한다. 전체 규칙은 위반 3건 수정과 함께 다음 PR | 지금은 문법 오류·정의되지 않은 이름만 잡는다 |
| 환경 격리 | 테스트마다 수정 / `conftest.py` 자동 픽스처 | 자동 픽스처 | 새 테스트도 자동으로 보호된다 | 그 두 변수를 셸로 주입해 테스트하는 방법은 막힌다 |
| 액션 버전 | SHA 고정 / 메이저 태그 | 메이저 태그 `@v7` | SHA 고정은 갱신 도구와 같이 넣어야 한다 → PR-11 | 태그가 바뀌면 따라간다 |

## 3. 독립 검토가 바꾼 것

계획 초안은 그대로 구현했다면 CI가 첫 실행에서 실패했거나, 더 나쁘게는 **틀린 채로 초록**이 됐다.

- `python scripts/check_schema.py`는 `app`을 import하지 못한다 → `python -m scripts.check_schema`.
- `setup-python`은 `backend/.python-version`을 알아서 읽지 않는다. 경로를 안 주면 실패 없이 러너의 기본 Python으로 돈다 → `python-version-file` 명시.
- 로컬에서 `DATABASE_URL` 없이 alembic을 돌리면 저장소 루트 `.env`가 가리키는 DB에 적용된다 → 검증은 저장소를 읽기 전용으로 마운트한 컨테이너 안의 복사본에서만 했다.
- 공개 저장소에 push하면 미수정 취약점을 적은 문서가 먼저 공개된다 → push를 사용자 결정으로 남겼다.

## 4. 검증 (직접 실행한 결과)

환경: `python:3.12-slim` + `postgres:15-alpine` 임시 컨테이너(끝난 뒤 삭제), 저장소는 읽기 전용 마운트 후 복사.

| 검사 | 결과 |
|---|---|
| `ruff check .` | All checks passed |
| pytest `-m "not postgres"` (3.12) | 238 passed, 1 deselected |
| pytest 전체, `TEST_POSTGRES_URL` 없음 (3.12 / 로컬 3.13.7) | 238 passed, 1 skipped |
| 같은 pytest, 셸에 `ENVIRONMENT=development ENABLE_AI_REPORT_GENERATION=false` | 238 passed (수정 전: 3 failed, 검토자 측정) |
| `alembic upgrade head` → `alembic check` → `check_schema` | 모두 종료 코드 0 |
| `alembic downgrade base` → `upgrade head` | 종료 코드 0 |
| pytest `-m postgres` (Postgres 15) | 1 passed |
| 프론트 `npm run lint`, `npm run build` (Node 24.21.0) | 종료 코드 0 (`npm ci`는 검토자가 깨끗한 컨테이너에서 확인) |
| `actionlint` | 지적 없음 |

**검사가 실패할 수 있는지** (실패하지 않는 검사는 검사가 아니다):

| 일부러 만든 상황 | 결과 |
|---|---|
| 빈 DB에 `check_schema` | 종료 코드 1, 누락 테이블 14개 출력 |
| 모델에 컬럼만 추가하고 `alembic check` | 종료 코드 255, `add_column users.ci_probe_column` |
| `CI=true`인데 `TEST_POSTGRES_URL` 없이 `-m postgres` | 종료 코드 1 |

## 5. GitHub 러너에서의 확인

| 확인 | 결과 | 근거 |
|---|---|---|
| PR #1의 다섯 검사 | 모두 통과 (`backend (py3.12)`, `backend (py3.13)`, `backend-lint`, `backend-postgres`, `frontend`) | https://github.com/SunWoo1213/AI-Invest/actions/runs/50593969308 |
| 버전 파일이 실제로 읽혔다 | `backend-postgres`·`backend-lint`가 CPython 3.12.16, 매트릭스가 3.12.16·3.13.18, 프론트가 `Resolved frontend/.nvmrc as 24`(24.24.0) | 같은 실행의 로그 |
| 일부러 깨뜨린 PR #2 (모델에 컬럼만 추가) | `backend-postgres`만 실패: `FAILED: New upgrade operations detected: add_column users.ci_probe_column`. 나머지 넷은 통과 | https://github.com/SunWoo1213/AI-Invest/actions/runs/50594154764 |

PR #2는 병합하지 않고 닫았고 브랜치를 지웠다. 같은 변경이 SQLite pytest에서는 통과했다는 점이 Postgres 작업을 따로 둔 이유를 보여 준다.

`main` push 때는 Vercel이 프론트를 배포한다(PR에는 미리보기 배포가 붙는다). Render는 정지했다(사용자 확인).

## 6. 남긴 것

- ruff 전체 규칙(지금 `--select F` 위반 3건) → 다음 PR.
- 커버리지, 비밀값 스캔, 액션 SHA 고정 → 계획 3.6절.
- `backend/package.json` 삭제 → PR-8.
