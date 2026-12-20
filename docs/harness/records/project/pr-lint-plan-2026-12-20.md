# PR-LINT 구현 계획: 백엔드 ruff 규칙 넓히기

- 작성일: 2026-12-20
- 상태: **독립 검토 반영 완료(2026-12-21).** 검토 결과와 반영 내용은 9절. 3.1의 설정과 5절의 단계는 반영 후 내용이다. 그 밖의 본문이 9절과 다르면 9절이 우선한다.
- 상위 계획: `pr-ci-plan-2026-12-20.md` 3.6절, 9절 2번("ruff 전체 규칙은 PR-CI 다음 별도 PR")
- 선행 조건: PR-CI 병합(`main` `0ed0045`). 충족됨.
- 근거 표기: [코드] 저장소에서 읽음, [측정] 이 계획을 쓰며 직접 실행함, [추정] 확인하지 못함.

## 1. 목적

CI의 `backend-lint`는 지금 문법 오류와 정의되지 않은 이름(`E9,F63,F7,F82`)만 잡는다. 이후 PR-1~PR-12가 계속 코드를 고치므로, 그 전에 **사람이 리뷰에서 잡던 것 중 기계가 잡을 수 있는 것**을 CI로 옮긴다.

가장 작은 변경: `backend/ruff.toml`의 규칙을 넓히고, 그 규칙이 지적하는 기존 코드를 고친다. **동작은 바꾸지 않는다.**

## 2. 현재 상태 [측정]

`main`의 `backend/`를 임시 컨테이너(`python:3.12-slim`, ruff 0.17.8)에 복사해 규칙 묶음별로 셌다.

| 묶음 | 위반 | 자동 수정 | 내용 |
|---|---|---|---|
| F (pyflakes) | 3 | 2 | 미사용 import 2(`models.py`의 `Column`, `price_providers.py`의 `quote`), 재정의 1 |
| I (import 정렬) | 33 | 33 | 순서만 |
| W (공백) | 8 | 8 | 빈 줄의 공백 |
| UP (최신 문법) | 92 | 88 | `Optional[X]`→`X \| None` 43, `timezone.utc`→`UTC` 24, `List`→`list` 16 등 |
| SIM (단순화) | 5 | 2 | |
| B (bugbear) | 83 | 0 | 78건이 `Depends()`를 인자 기본값에 쓴 것(FastAPI 정상 사용법) |
| ASYNC | 9 | 0 | 블로킹 HTTP 호출 2, `timeout` 인자 7 |
| E501 (줄 길이) | 811 | 0 | |
| S (보안) | 709 | 0 | 703건이 테스트의 `assert` |
| 포매터 | 74개 파일 중 62개 | 전부 | |

## 3. 결정과 이유

### 3.1 켜는 규칙

```toml
target-version = "py312"
line-length = 120

[lint]
select = ["E4", "E7", "E9", "F", "W", "I", "UP", "SIM", "B", "ASYNC"]
ignore = [
    "UP042",    # (str, Enum) -> StrEnum은 str()/format() 결과를 바꾼다
    "SIM114",   # 시세 라우팅 분기를 or/and 한 줄로 합쳐 읽기 어렵게 만든다
    "SIM108",   # 제안되는 삼항식이 더 읽기 어렵다
    "ASYNC109", # timeout 매개변수 이름에 대한 스타일 규칙
]

[lint.isort]
known-third-party = ["alembic"]  # backend/alembic/ 폴더 때문에 라이브러리가 first-party로 분류된다

[lint.flake8-bugbear]
extend-immutable-calls = ["fastapi.Depends", "fastapi.Security"]
```

이 설정으로 돌린 결과 [측정]: 146건, 그중 133건이 안전한 자동 수정. 자동 수정 뒤 10건이 남는다. `E4`, `E7`은 위반이 없다.

| 결정 | 선택지 | 선택 | 이유 | 대가 |
|---|---|---|---|---|
| `Depends()` 78건 | B008 전체 끄기 / FastAPI 호출만 예외 | FastAPI 호출만 예외(`extend-immutable-calls`) | B008이 잡으려는 진짜 실수(`def f(x=[])`류의 호출 기본값)는 계속 잡는다 | 새 FastAPI 의존성 함수를 쓰면 목록에 더해야 한다 |
| UP042 (`class X(str, Enum)` → `StrEnum`) 2건 | 수정 / 무시 | **무시** | `StrEnum`은 `str(member)`와 `format()` 결과가 바뀐다(`"SubscriptionTier.FREE"` → `"FREE"`). 동작 변경이라 이 PR의 범위가 아니다 | 규칙 하나를 끈 채 둔다 |
| 줄 길이 E501 811건 | 켠다 / 안 켠다 | 안 켠다 | 포매터 없이 손으로 811곳을 고치는 것은 가치가 없다 | 긴 줄이 남는다 |
| 포매터(`ruff format`) | 지금 적용 / 미룸 | **미룸** | 62개 파일을 다시 쓴다. PR-1~PR-12가 고칠 파일의 diff와 `git blame`이 흐려지고, 진행 중인 브랜치가 없을 때 한 번에 하는 것이 맞다. 후보 시점은 PR-12(구조 분리) 직전 | 서식이 통일되지 않은 채 간다 |
| S (보안) | 켠다 / 안 켠다 | 안 켠다 | 703건이 테스트의 `assert`. 보안 스캔은 PR-11에서 규칙을 골라 켠다 | — |
| ASYNC 9건 | 지금 수정 / 기록만 | **기록만** | 블로킹 호출 2건은 실제 문제지만 고치면 동작이 바뀐다. 해결 계획이 PR-7(블로킹 제거)에 배정했다. 위치를 기록 문서에 남기고 규칙은 PR-7에서 켠다 | PR-7 전까지 CI가 새 블로킹 호출을 못 막는다 |

### 3.2 자동 수정 뒤 남는 10건의 처리 [측정으로 확인한 위치]

| 위치 | 규칙 | 처리 | 동작 변화 |
|---|---|---|---|
| `app/api/deps.py` 2곳, `app/main.py` 2곳 | B904 `except` 안에서 `raise` | `raise … from exc`로 원인을 잇는다 | 없음. 응답은 같고 트레이스백에 원인이 붙는다. 단, `main.py`의 `/api/market/history` 500 처리는 예외 문자열에 API 키가 있을 수 있어 `redact_secrets`를 거친다. `from exc`가 로그에 원문을 남기는지 구현 때 확인하고, 남기면 `from None`을 쓴다 |
| `app/core/config.py:226` | B018 쓸모없는 표현식 `parsed.port` | `_ = parsed.port`. 포트 검증을 일으키려는 의도된 접근이다 | 없음 |
| `app/main.py`, `app/services/chat_llm.py` | SIM105 `try/except/pass` | `contextlib.suppress(...)` | 없음 |
| `app/services/chat_tools.py:162` | SIM103 | `return find_category(query) is not None` | 없음 |
| `app/schemas.py` 2곳 | UP042 | 무시(3.1) | — |

`price_providers.py:491`의 F811(`quote` 재정의)은 버그가 아니다 [코드]. 10행에서 import한 `urllib.parse.quote`를 아무도 쓰지 않고, 491행의 `quote`는 FMP 응답을 담는 지역 변수다. 미사용 import를 지우면 함께 사라진다.

### 3.3 자동 수정이 동작을 바꾸지 않는다는 근거

| 변경 종류 | 왜 안전한가 | 확인 방법 |
|---|---|---|
| import 정렬 33 | 순서만 바뀐다. 부작용 있는 import 순서 의존이 있으면 깨질 수 있다 | pytest, 앱 import(`python -c "import app.main"`) |
| `Optional[X]` → `X \| None` 43 (대부분 `models.py`의 `Mapped[Optional[…]]`) | SQLAlchemy 2.0과 pydantic v2는 3.10+에서 두 표기를 같게 본다 [추정] | **`alembic check`** — nullable 추론이 달라지면 여기서 드러난다. OpenAPI 스키마를 수정 전후로 떠서 비교 |
| `timezone.utc` → `datetime.UTC` 24 | 3.11+에서 같은 객체다 | pytest |
| `List`/`Dict` → `list`/`dict` 16 | 같은 타입 | pytest, OpenAPI 비교 |
| 미사용 import 제거 2 | 다른 모듈이 그 이름을 다시 import하지 않는지 확인 | `grep`, pytest |

미리 돌려 본 결과 [측정]: 위 설정으로 자동 수정한 복사본에서 pytest `238 passed, 1 skipped`. 변경량은 34개 파일, +216/−166줄(가장 큰 것은 `models.py` 139줄).

## 4. 변경 파일

| 파일 | 변경 |
|---|---|
| `backend/ruff.toml` | 3.1의 설정 |
| `backend/app/**`, `backend/tests/**`, `backend/scripts/**`, `backend/alembic/**` 중 34개 안팎 | 자동 수정 |
| `deps.py`, `main.py`, `config.py`, `chat_llm.py`, `chat_tools.py` | 수동 수정 8건 |
| `docs/harness/records/project/pr-lint-ruff-rules-2026-12-20.md` | 학습 기록. ASYNC 9건의 위치를 PR-7 인계 항목으로 적는다 |
| `.github/workflows/ci.yml` | **바꾸지 않는다.** `ruff check .`가 `ruff.toml`을 읽는다 |

확인할 것: 미리 돌린 diff에 BOM 문자(`U+FEFF`)가 든 줄이 하나 보였다 [측정]. 어느 파일이 BOM으로 시작하는지 찾고, 자동 수정이 BOM을 옮기거나 지우는지 구현 때 확인한다.

## 5. 구현 단계 (검토 반영)

모든 커밋이 **그 시점의 설정으로 lint를 통과**하도록 순서를 잡는다. 설정을 먼저 커밋하면 `main`에 빨간 커밋이 남는다.

1. `main`에서 `pr-lint/ruff-rules` 브랜치.
2. **기준선**: `main`의 `backend/`를 컨테이너에 복사해 OpenAPI 스키마와 ORM mapper 덤프(테이블·컬럼·nullable, relationship의 `uselist`·방향·컬렉션 종류)를 뜬다. CI와 같은 더미 env를 준다.
3. **커밋 A — 자동 수정(코드만)**: 새 설정 파일을 저장소 밖에 두고 `ruff check --fix --config <파일>`. `ruff.toml`은 아직 바꾸지 않는다. 옛 규칙으로 통과한다.
4. **커밋 B — 수동 수정**: 3.2의 8건(`main.py` 두 곳은 `from None`, `deps.py` 두 곳은 `from exc`), `community.py`의 BOM 제거, `notification_service.py` 두 줄에 `# noqa: ASYNC210`과 이유.
5. **커밋 C — 설정**: `ruff.toml`, `alembic/script.py.mako`의 import 순서(새 마이그레이션이 lint를 통과하게).
6. **검증**(컨테이너 복사본): `ruff check .` 0건, pytest 238 passed, OpenAPI·mapper 덤프가 기준선과 같다, 임시 Postgres에서 alembic 4종, `alembic revision --autogenerate`로 만든 빈 리비전이 lint를 통과.
7. 기록 문서(커밋 D), push → PR → CI 5개 → 병합. 저장소가 rebase 병합을 허용하면 rebase(커밋 구분이 `main`에 남는다), 아니면 squash하고 구분은 PR 본문에 남긴다.

## 6. 위험

| 위험 | 대응 |
|---|---|
| `Mapped[X \| None]`로 바뀐 모델에서 컬럼 nullable 추론이 달라질 가능성 | `alembic check`(CI의 `backend-postgres`에도 있다). 차이가 나면 해당 파일만 UP045를 되돌리고 원인을 기록 |
| import 순서 의존 | pytest와 앱 import. 순환 import가 드러나면 그 파일만 `# isort: skip`과 이유 |
| 34개 파일을 건드려 다른 브랜치와 충돌 | 지금 열린 브랜치가 없다 [측정: `git branch`]. 그래서 PR-1 전에 한다 |
| 규칙이 앞으로의 PR을 귀찮게 한다 | 켠 규칙은 모두 자동 수정되거나 명확한 실수다. 거짓 양성이 나오면 줄 단위 `noqa`와 이유를 적는다 |

Risky Change: 없다(스키마, 인증, 스케줄러, 파일 삭제 없음).

## 7. 완료 조건

- `ruff check .`가 넓힌 규칙으로 0건.
- pytest 238 passed(+1 skipped), OpenAPI 스키마가 수정 전과 같다, `alembic check` 통과.
- PR의 CI 5개 통과.
- 기록 문서에 ASYNC 9건의 위치가 PR-7 인계로 적혀 있다.

## 8. 열린 결정

없다. 범위는 사용자가 승인했다(2026-12-20 "추천안대로").

## 9. 독립 검토 (2026-12-21)

- 검토자: 계획을 쓴 맥락을 받지 않은 별도 에이전트(`pstack:poteto-agent`, opus high). 계획서와 저장소만 받았다.
- 방법: `git archive main backend` 복사본에 설정을 적용해 자동 수정·수동 수정을 실제로 하고, pytest(3.12·3.13), OpenAPI 비교, ORM mapper 덤프 비교, Postgres 15의 alembic 검사, 라우팅 117개 조합 비교, 예외 응답·로그 비교를 돌렸다.
- 결론: **자동 수정과 수동 수정 8건은 동작을 바꾸지 않는다(측정).** 커밋 순서, 검증 수단, isort 설정은 고쳐야 한다. 11건 모두 반영했다.

| # | 지적 | 심각도 | 반영 |
|---|---|---|---|
| 1 | 설정을 먼저 커밋하면 `main`에 lint 실패 커밋이 남는다. 5절 3번과 7번이 서로 어긋난다 | 필수 | 순서를 자동 수정 → 수동 수정 → 설정으로 뒤집음 (5절) |
| 2 | `alembic check`는 `Optional`→`\| None` 변경을 시험하지 못한다. 43개 컬럼이 모두 `nullable=`을 직접 적는다. 진짜 위험은 relationship의 `Mapped[List[…]]`→`list[…]` 15곳(`uselist`를 정함)인데 alembic도 OpenAPI도 안 본다 | 권장 | ORM mapper 덤프 비교를 검증에 추가 (5절 2·6번). 검토자 측정: 테이블 14, 컬럼 126, relationship 32개가 수정 전후 같다 |
| 3 | 표에 없는 자동 수정이 있다: `asyncio.TimeoutError`→`TimeoutError` 3건, `.encode("utf-8")`→`.encode()` 1건(둘 다 안전), **SIM114 2건이 시세 라우팅 분기를 `or`/`and` 한 줄로 합친다** | 권장 | SIM114를 끔. 동작은 같지만(117개 조합 측정) "조건 하나에 공급자 하나"인 표 구조가 무너진다 |
| 4 | `backend/alembic/` 폴더 때문에 라이브러리 `alembic`이 first-party로 분류된다. 새 마이그레이션은 템플릿의 import 순서 때문에 lint에 실패한다 | 권장 | `known-third-party = ["alembic"]`, `script.py.mako` 수정. `known-first-party`는 필요 없어 지움 |
| 5 | B904: 원인 예외는 원래도 `__context__`로 붙어 있다. 세 방식 모두 응답과 로그가 같다(측정). "구현 때 확인"은 필요 없다 | 권장 | 예외 원문을 일부러 숨기는 `main.py` 두 곳은 `from None`, `deps.py` 두 곳은 `from exc` |
| 6 | ASYNC를 지금 켜면 동작 변경 없이 PR-1~6의 새 블로킹 호출을 막는다 | 권장 | **켬**(사용자에게 보고한 "기록만"에서 바뀜). 기존 2건(`notification_service.py:1065`, `1137`)은 `noqa`와 "PR-7에서 제거", 스타일 규칙 ASYNC109는 끔 |
| 7 | `extend-immutable-calls`는 `Depends` 하나로 충분하다 | 선택 | `Depends`, `Security`만 |
| 8 | 수치 정정: 계획의 설정 그대로면 144건·133 자동·8 남음. "열린 브랜치 없음"은 "backend를 건드리는 열린 브랜치 없음". 기준선 명령에는 더미 env가 필요 | 선택 | 반영 |
| 9 | BOM은 `app/api/community.py` 하나. 자동 수정 뒤에도 남는다 | 선택 | 수동 커밋에서 제거 |
| 10 | import 줄바꿈이 줄 길이 기준을 따른다. 지금 정하지 않으면 88 기준으로 감싼 줄이 남는다 | 선택 | `line-length = 120`(E501은 켜지 않는다), SIM108 끔 |
| 11 | S를 미루는 이유는 "assert 703건"이 아니다. 테스트를 예외로 두면 5건이 남고, 그것이 PR-7 범위와 겹치거나 오탐이다 | 선택 | 이유 정정. PR-11로 미루는 결정은 유지 |

확인하지 못한 것: `contextlib.suppress`와 `try/except`의 `BaseExceptionGroup` 경계 사례(이 코드에서는 일어나지 않을 것으로 본다), 실제 GitHub 러너 실행.
