# PR-LINT 기록: 백엔드 정적 검사 규칙 넓히기

- 날짜: 2026-12-21
- 브랜치: `pr-lint/ruff-rules`
- 계획과 독립 검토: `pr-lint-plan-2026-12-20.md` (지적 11건 반영)
- 동작 변화: **없음** (4절에서 확인)

## 1. 문제

CI의 `backend-lint`는 문법 오류와 정의되지 않은 이름만 잡았다. 그래서 다음이 리뷰어의 눈에만 달려 있었다.

- 쓰지 않는 import가 남는다(실제로 2건 있었다).
- 비동기 함수 안에서 블로킹 호출을 한다(실제로 2건 있다. 서버 전체가 그 호출 동안 멈춘다).
- `except` 안에서 예외를 다시 던질 때 원인이 끊긴다(4건).
- 파일마다 import 순서와 타입 표기(`Optional[X]`, `List[X]`, `X | None`)가 다르다.

앞으로 PR-1~PR-12가 코드를 계속 고친다. 기계가 잡을 수 있는 것은 그 전에 기계에게 넘긴다.

## 2. 선택지와 선택

| 결정 | 선택지 | 선택 | 이유 | 대가 |
|---|---|---|---|---|
| 어떤 규칙을 켜나 | 전부 / 위반 수를 재고 고른다 | 재고 고른다 | 묶음별 위반: F 3, I 33, W 8, UP 92, SIM 5, B 83, ASYNC 9, 줄 길이 811, 보안 709. 숫자를 보지 않고 켜면 800건짜리 PR이 된다 | 일부 규칙은 꺼진 채 간다 |
| `Depends()` 78건 (B008) | 규칙 끄기 / FastAPI 호출만 예외 | 예외만 | 이 규칙이 잡으려는 진짜 실수(`def f(x=[])`)는 계속 잡는다 | 설정 한 줄 |
| `(str, Enum)` → `StrEnum` (UP042) | 고친다 / 끈다 | 끈다 | `str(SubscriptionTier.FREE)`가 `'SubscriptionTier.FREE'`에서 `'FREE'`로 바뀐다. 동작 변경이다 | — |
| 분기 합치기 (SIM114) | 자동 수정 / 끈다 | 끈다 | 시세 공급자 라우팅을 `or`와 `and`가 섞인 한 줄로 합친다. 결과는 같지만(117개 조합 확인) "조건 하나에 공급자 하나"인 구조가 무너진다 | — |
| 블로킹 호출 (ASYNC210) 2건 | 지금 고친다 / 규칙만 켜고 기존 2건은 표시 | 표시 | 고치면 동작이 바뀌고 PR-7의 일이다. 규칙을 켜 두면 그 전에 **새로** 생기는 것은 막는다 | `noqa` 2줄 |
| 포매터 | 지금 / 나중 | 나중 | 74개 파일 중 62개를 다시 쓴다. 이후 PR의 diff와 `git blame`이 흐려진다 | 서식이 통일되지 않은 채 간다 |
| 커밋 순서 | 설정 → 수정 / 수정 → 설정 | 수정 → 설정 | 설정을 먼저 넣으면 그 커밋에서 lint가 실패한다. 모든 커밋이 그 시점의 설정으로 통과해야 한다 | — |

## 3. 바꾼 코드

커밋 3개로 나눴다. **1번은 기계가, 2번은 사람이 고쳤다.** 리뷰는 2번을 꼼꼼히 보면 된다.

### 커밋 1 — 자동 수정 (31개 파일, +172/−152)

| 종류 | 전 | 후 | 왜 같은가 |
|---|---|---|---|
| 타입 표기 (43곳, 전부 `models.py`) | `Mapped[Optional[str]]` | `Mapped[str \| None]` | 43개 컬럼이 모두 `nullable=`을 직접 적는다. 표기는 nullable에 영향을 주지 않는다 |
| 컬렉션 표기 (16곳) | `Mapped[List["Comment"]]` | `Mapped[list["Comment"]]` | 이 표기가 관계의 "여러 개" 여부를 정한다. ORM 덤프를 전후 비교해 같음을 확인(4절) |
| 시간대 (24곳) | `datetime.now(timezone.utc)` | `datetime.now(UTC)` | 3.11부터 `datetime.UTC is timezone.utc` |
| 시간 초과 (3곳) | `except asyncio.TimeoutError:` | `except TimeoutError:` | 3.11부터 같은 클래스 |
| import 정렬 (33곳) | 섞인 순서 | 표준 → 외부 → 내부 | 순서만 바뀐다 |
| 미사용 import (2곳) | `from urllib.parse import quote, unquote` | `from urllib.parse import unquote` | `quote`는 아무도 쓰지 않았다 |

### 커밋 2 — 수동 수정 (8개 파일, +15/−21)

**(a) 예외의 원인 잇기 — `app/api/deps.py`**

```python
# 전
except JWTError:
    raise credentials_exception
# 후
except JWTError as exc:
    raise credentials_exception from exc
```

`from exc`는 "이 예외는 저 예외 때문에 났다"를 명시한다. 응답은 같다(401).

**(b) 예외의 원인 끊기 — `app/main.py`의 `/db-check`, `/api/market/history`**

```python
# 전
raise HTTPException(status_code=500, detail=redact_secrets(str(e)))
# 후
raise HTTPException(status_code=500, detail=redact_secrets(str(e))) from None
```

같은 규칙인데 여기서는 반대로 `from None`을 썼다. 이 두 곳은 원래 예외에 DB 주소나 API 키가 들어 있을 수 있어 **일부러 숨기는** 코드다. `from None`은 원인 예외를 따라 나오지 않게 한다. 세 가지 방식(원본, `from e`, `from None`) 모두 응답과 로그가 같다는 것을 검토자가 실제 요청으로 확인했다.

**(c) 조용히 무시하는 예외 — `app/main.py`, `app/services/chat_llm.py`**

```python
# 전
try:
    await warmup_task
except (asyncio.CancelledError, Exception):
    pass
# 후
with suppress(asyncio.CancelledError, Exception):
    await warmup_task
```

**(d) 의도를 드러내기 — `app/core/config.py`**

```python
# 전
try:
    parsed.port          # 값을 쓰지 않는 표현식
# 후
try:
    _ = parsed.port      # 포트가 잘못되면 여기서 ValueError가 난다
```

값을 쓰려는 것이 아니라 검증을 일으키려는 접근이다. `_ =`로 "일부러 버린다"를 표시했다. 포트 99999에서 오류가 그대로 나는 것을 확인했다.

**(e) 그 밖**
- `chat_tools.py`: `if x: return True; return False` → `return x`.
- `notification_service.py:1065, 1137`: `# noqa: ASYNC210 - 블로킹 호출, PR-7에서 제거`.
- `community.py`: 파일 맨 앞의 BOM(보이지 않는 3바이트 `EF BB BF`) 제거.

### 커밋 3 — 설정

`backend/ruff.toml`의 규칙을 넓히고, `alembic/script.py.mako`(새 마이그레이션 파일의 틀)의 import 순서를 맞췄다. 틀을 안 고치면 앞으로 만드는 마이그레이션이 전부 lint에 걸린다.

## 4. 검증 결과

`main`과 이 브랜치의 `backend/`를 각각 `python:3.12-slim` 컨테이너에 복사해 비교했다.

| 확인 | 방법 | 결과 |
|---|---|---|
| API 계약이 같다 | OpenAPI 스키마를 정렬해 떠서 바이트 비교 | 같음 (61,033바이트) |
| DB 모델이 같다 | 테이블·컬럼·nullable·인덱스·관계(`uselist`, 방향)를 떠서 비교 | 같음 (33,807바이트) |
| 테스트 | pytest | 238 passed, 1 skipped |
| 마이그레이션 | Postgres 15에서 upgrade, check, check_schema, downgrade→upgrade | 모두 종료 코드 0 |
| lint | 최종 커밋(새 규칙) / 그 앞 커밋(옛 규칙) | 둘 다 통과 |
| 새 마이그레이션 | `alembic revision`으로 만든 파일의 import 순서 | 통과 |

`alembic check`만으로는 부족했다는 점이 이번 검토의 핵심이다. 관계 정의는 DB 스키마에 나타나지 않으므로, 관계가 "하나"에서 "여러 개"로 바뀌어도 `alembic check`는 통과한다. 그래서 ORM을 직접 떠서 비교했다.

## 5. 독립 검토가 바꾼 것

- 커밋 순서를 뒤집었다(설정을 먼저 넣으면 빨간 커밋이 `main`에 남는다).
- 검증에 ORM 덤프 비교를 넣었다(위).
- SIM114를 껐다. 계획 초안은 이 자동 수정이 라우팅 코드를 바꾼다는 것을 몰랐다.
- 라이브러리 `alembic`이 폴더 이름 때문에 내부 모듈로 분류되는 것을 고쳤다.
- ASYNC를 "기록만"에서 "켜고 기존 2건 표시"로 바꿨다.

## 6. 결과

- CI가 잡는 것: 미사용 import·변수, import 순서, 낡은 타입 표기, 흔한 버그 패턴, 비동기 함수 안의 블로킹 호출.
- 지금 위반 0건. 꺼 둔 규칙 4개와 `noqa` 2줄에는 이유가 적혀 있다.

## 7. 배운 개념

- **정적 검사(lint)**: 코드를 실행하지 않고 읽어서 실수를 찾는 도구. 테스트가 "돌려 보니 맞다"라면 lint는 "읽어 보니 이상하다"다.
- **예외 연쇄**: `raise B from A`는 원인을 잇고, `raise B from None`은 끊는다. 숨겨야 할 정보가 원인에 있으면 끊는다.
- **이벤트 루프 블로킹**: `async` 함수 안에서 기다리는 동안 양보하지 않는 호출(`urlopen`, `time.sleep`)을 하면 그동안 서버가 다른 요청을 처리하지 못한다.
- **기계 수정과 사람 수정의 분리**: 대량 자동 변경을 따로 커밋하면 리뷰어는 사람이 판단한 부분에만 집중할 수 있다.

## 8. 남긴 것

| 항목 | 넘긴 곳 |
|---|---|
| 블로킹 호출 2건 수정(`notification_service.py:1065, 1137`), `noqa` 제거 | PR-7 |
| 보안 규칙(S). 테스트를 빼면 5건: `urlopen` 3건(PR-7 범위), `token_type="bearer"` 오탐 2건 | PR-11 |
| 포매터와 줄 길이(120 기준 37건) | PR-12 직전 |
| `StrEnum` 전환 | 필요가 생기면 동작 변경 PR로 |
