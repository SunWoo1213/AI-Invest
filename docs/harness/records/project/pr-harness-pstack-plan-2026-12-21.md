# 하네스를 pstack 기준으로 정리하는 계획

- 작성일: 2026-12-21
- 상태: **계획. 독립 검토 전이다.** 검토 결과는 8절에 붙인다.
- 앞선 계획: `pr-principles-plan-2026-12-21.md`(구현하지 않음). 그 독립 검토(9절)가 이 계획의 재료다.
- 근거 표기: [측정] 이 세션에서 실행함 · [코드] 저장소에서 읽음 · [pstack] 설치된 pstack 0.15.46의 문서 · [지시] 사용자가 정함 · [검토] 앞선 계획의 독립 검토.

## 1. 무엇이 바뀌나

사용자 결정(2026-12-21): 하네스의 구성은 바뀔 수 있고, 지금은 pstack에 맞춘다. 기존 개발 방식을 그 기준으로 정리한다.

바뀌는 것은 네 가지다.

1. 일반 개발 원칙을 이 저장소에 다시 쓰지 않는다. pstack의 원칙 24개를 쓴다.
2. 프로젝트 고유 규칙은 `CLAUDE.md`의 "규칙과 강제 수단" 표 하나에 둔다. 강제 수단이 없는 규칙이 표에서 드러난다. [pstack] `skills/correct/SKILL.md` "Keep the rule table"
3. 검사로 만들 수 있는 규칙은 검사로 옮긴다. 순서는 구조 → 타입·린트 → 테스트 → 문서다. [pstack] 같은 파일 "Fix each class at the highest level that works"
4. PR 본문은 pstack 형식으로 바꾼다. 옛 기능 문서는 규칙을 거둔 뒤 이력으로 동결한다.

사용자가 pstack과 다르게 두기로 한 것(추천안 승인, 2026-12-21):

| 항목 | pstack | 이 프로젝트 | 이유 |
|---|---|---|---|
| 계획의 독립 검토 | 계획에는 검토 단계가 없다. 검토는 diff에 한다 | 단계마다 계획서 → 독립 검토 → 보고 → 구현 | 검토가 실제 결함을 찾아 왔다(앞선 계획의 전제 두 개 포함). 단, 검토자는 코드를 읽고 실행해 확인한다. 코드 없이 추상적으로 따지지 않는다 |
| 학습 기록 | PR 본문과 결정 표 | PR마다 전/후 코드, 이유, 결과를 `records/project/`에 남긴다 | 공부용 기록은 사용자의 목적이고 pstack이 다루지 않는다 |
| PR 본문 | 6개 섹션 | 6개 섹션 + "되돌리는 법" | 되돌리는 방법은 pstack 형식에 자리가 없다 |

## 1A. 유연성: 하네스를 지우고 바꿀 수 있게 (사용자 지시, 2026-12-21 추가)

사용자 지시: "하네스 구성은 pstack 위주로 한다. 이 하네스는 내가 바꾸고 싶을 때 삭제하고 바꿀 수 있어야 하고, 유연함이 중요하다."

이 절은 1절과 4절보다 우선한다. 어긋나는 곳은 이 절을 따른다.

### 1A.1 지금 pstack에 묶인 곳 [측정] `git grep`

| 곳 | 묶인 정도 |
|---|---|
| `.claude/rules/pstack-workflow.md` | pstack 전용. 6곳 |
| `CLAUDE.md:29` | 위 파일을 이름으로 링크. 1곳 |
| `.claude/skills/verify-ai-invest/SKILL.md`, `verify-notification-delivery/SKILL.md` | 각 1곳(관리 스킬 안내). 스크립트는 pstack 없이 돈다 |
| `docs/harness/records/` 5개 파일 | 당시 기록. 고치지 않는다 |
| 저장소 밖: `~/.claude/rules/pstack-models.md`, `pstack-usage.md`, `~/.claude/settings.json`의 플러그인 켜기 | 사용자 개인 설정 |
| CI, 테스트, 백엔드·프론트 코드, `docs/process/` | 0곳 |

묶인 곳은 이미 적다. 문제는 **앞으로 늘어나는 것**과, 1절의 계획이 하네스와 무관한 규칙을 pstack 파일에 넣으려 했다는 점이다(4.2의 "pstack과 다르게 두는 것" 표). 그 파일을 지우면 사용자의 규칙이 함께 사라진다.

### 1A.2 세 층으로 나눈다

| 층 | 무엇 | 어디 | 하네스를 바꿀 때 |
|---|---|---|---|
| 0. 프로젝트 | 검사(CI, 린트, 테스트, 브랜치 보호), PR 템플릿과 안내서, 기록, 계획 | `.github/`, `backend/`, `docs/process/`, `docs/harness/records/` | 그대로 남는다. pstack이라는 말이 없다 |
| 1. 프로젝트 규칙 | 규칙과 강제 수단 표, 사용자가 정한 일하는 방식(계획 검토 관문, 학습 기록, 직접 push 금지), 권한, 검증 스킬 | `CLAUDE.md`, `.claude/settings.json`, `.claude/skills/verify-*` | 그대로 남는다. 도구(Claude Code)를 바꿀 때만 옮긴다 |
| 2. 하네스 어댑터 | "이 프로젝트의 단계마다 그 하네스의 어떤 스킬을 쓰는가"만 | `.claude/rules/pstack-workflow.md` 한 파일 + 플러그인 켜기 설정 | **이 층만 지우고 새로 쓴다** |

규칙:
- 층 0과 1은 층 2를 이름으로 가리키지 않는다. `.claude/rules/`의 파일은 Claude Code가 세션마다 자동으로 읽으므로 `CLAUDE.md`가 링크할 필요가 없다(검토자가 공식 문서로 확인).
- 사용자의 규칙은 층 1에 둔다. 층 2에는 "그 규칙을 pstack의 어떤 스킬로 실행하는가"만 둔다.
- PR 형식은 pstack에서 가져오지만, 가져온 뒤에는 프로젝트의 템플릿이다(층 0). 템플릿과 안내서에 pstack이라는 말을 쓰지 않는다.

### 1A.3 바꾸는 절차를 문서로 둔다

- [ ] `docs/process/HARNESS.md`를 새로 쓴다(한 쪽 이내): 세 층, 지금 쓰는 하네스(한 줄), 지우는 절차, 새 하네스를 붙이는 절차.

지우는 절차(pstack 기준):
1. `.claude/rules/pstack-workflow.md`를 지운다.
2. `HARNESS.md`의 "지금 쓰는 하네스" 줄을 고친다.
3. (개인 설정) `~/.claude/rules/pstack-models.md`, `pstack-usage.md`를 지우고 `/plugin`에서 pstack을 끈다.

붙이는 절차: `.claude/rules/<하네스>-workflow.md` 한 파일에 "단계 → 그 하네스의 스킬" 표를 쓴다. 층 0과 1은 고치지 않는다.

### 1A.4 경계를 검사로 지킨다

- [ ] CI에 검사 하나를 둔다: `pstack` 또는 `poteto`라는 말이 허용된 곳 밖에 있으면 실패한다. 허용: `.claude/rules/*-workflow.md`, `docs/process/HARNESS.md`, `docs/harness/records/`. 오류 메시지는 "하네스 전용 내용은 `.claude/rules/<하네스>-workflow.md`에 둔다"고 알려 준다.
- 지금 걸리는 곳은 `CLAUDE.md:29`와 검증 스킬 `SKILL.md` 2곳이다. H1에서 고친다(스킬의 관리 안내는 "스킬 관리 방법은 `.claude/rules/`의 하네스 파일을 본다"로 바꾼다).
- [ ] 지우기 연습: 임시 복사본에서 어댑터 파일을 지우고 CI의 명령(`ruff`, `pytest`, 링크 확인, 위 검사)을 돌려 모두 통과하는지 본다. 결과를 학습 기록에 붙인다.

### 1A.5 일부러 남기는 묶임

| 묶임 | 남기는 이유 | 푸는 비용 |
|---|---|---|
| CI `verify-skill`과 `test_verify_skill_contract.py`가 `.claude/skills/verify-ai-invest/scripts/`를 경로로 쓴다 | 스킬 폴더는 pstack의 것이 아니라 Claude Code가 읽는 형식이다. 스크립트는 bash와 Python이고 pstack 없이 돈다. pstack을 지워도 동작한다 | 도구 자체를 바꾸면 스크립트를 `tools/verify/`로 옮긴다. 고칠 곳: `ci.yml` 1곳, 계약 테스트 1곳, `SKILL.md`, `CLAUDE.md` |
| 규칙 표가 `CLAUDE.md`에 있다 | 지금 쓰는 도구가 읽는 파일이다 | 도구를 바꾸면 그 도구의 지침 파일로 옮기거나 가져오기(import) 한 줄을 쓴다 |
| `frontend-design` 플러그인 | 디자인 스킬은 pstack에 없다. 어댑터 파일의 한 줄로만 언급한다 | 한 줄 삭제 |

### 1A.6 이 절 때문에 4절에서 바뀌는 것

- 4.1: `CLAUDE.md`에서 `pstack-workflow.md` 링크를 뺀다. 1절의 "다르게 두는 것" 세 가지(계획 검토 관문, 학습 기록, 되돌리는 법)는 pstack과의 차이로 적지 않고 프로젝트 규칙으로 `CLAUDE.md`와 `PR_GUIDE.md`에 둔다(대부분 이미 있다).
- 4.2: `pstack-workflow.md`에는 단계 → 스킬 표, 스킬을 여는 방법, 없는 스킬(`/deslop`)을 건너뛴다는 것, worktree 사용만 둔다. "이 파일은 지워도 된다. 절차는 `docs/process/HARNESS.md`"를 첫 줄에 적는다.
- 4.3: 템플릿과 `PR_GUIDE.md`에 pstack이라는 말을 쓰지 않는다.
- 4.5: `superpowers`를 끄는 설정은 층 1(`.claude/settings.json`)이다. 하네스를 바꾸면 이 줄도 `HARNESS.md`의 절차에 따라 다시 정한다.

## 2. PR 순서와 의존

| PR | 내용 | 의존 | 건드리는 파일 |
|---|---|---|---|
| H1 | 문서와 설정: 규칙 표, PR 형식, 옛 기능 문서 동결, `superpowers` 끄기 | 없음 | `CLAUDE.md`, `.claude/rules/pstack-workflow.md`, `.claude/settings.json`, `.github/pull_request_template.md`, `docs/process/PR_GUIDE.md`, `docs/harness/feature-index.md`, `docs/harness/features/*.md`, `docs/architecture/` 4개, `docs/README.md` |
| H2 | 검사: 린트 규칙 3개, 라우터 세션 호출 테스트, 테스트의 네트워크 차단 | H1(규칙 표의 "강제 수단" 칸을 채움) | `backend/ruff.toml`, `backend/pytest.ini`, `backend/requirements-dev.txt`, `backend/tests/test_layering.py`(새 파일), 기존 위반 줄의 `noqa`, `CLAUDE.md`의 표 |

H2는 동작을 바꾸지 않는다. 기존 위반은 고치지 않고 줄마다 예외로 표시한다. 고치는 일은 줄기 B·E의 PR이 한다(예: 시간대는 R-05, `urlopen`은 PR-7).

## 3. 먼저 돌려 본 것

| 질문 | 방법 | 결과 |
|---|---|---|
| ruff `TID251`로 설정 직접 읽기와 `urlopen`을 잡을 수 있나 | 임시 설정 파일에 `banned-api` 3개(`os.getenv`, `os.environ`, `urllib.request.urlopen`)를 두고 `ruff check --select TID251` [측정] ruff 0.17.8 | `app/` 5곳: `config.py:186`(부트스트랩, 정당), `macro_service.py:30`, `notification_service.py:1065, 1137, 1163`. 앞선 검토가 "ruff ASYNC는 1163을 못 본다"고 한 곳을 `TID251`은 잡는다. `tests/` 16곳은 테스트의 환경 조작이라 폴더 예외로 둔다 |
| ruff `DTZ`가 잡는 곳 | 같은 방법, `--select DTZ` [측정] | 17곳: `DTZ005` 13, `DTZ003` 2, `DTZ006` 1, `DTZ007` 1. 파일별로 `app/` 13, `scripts/grant_subscription.py` 2, `tests/test_macro_service.py` 2 |
| 테스트에서 네트워크를 막아도 통과하나 | `pytest-socket` 0.8.1을 임시 환경에 설치하고 `pytest --disable-socket --allow-unix-socket` [측정] | 241 passed, 1 skipped. 막기 전과 같다 |

확인하지 않은 것: `pytest -m postgres`(CI의 `backend-postgres`)가 소켓 차단과 함께 도는지. 127.0.0.1의 Postgres에 붙으므로 `--allow-hosts=127.0.0.1,localhost`가 필요할 것으로 본다(추정). H2의 CI에서 확인한다.

## 4. PR H1: 문서와 설정

### 4.1 `CLAUDE.md`

- [ ] "금지"와 "일하는 순서"를 **"규칙과 강제 수단" 표**로 합친다. 규칙은 지금 있는 9개(금지 4, 순서 5)에 아래를 더한다. 문서 길이는 200줄을 넘지 않는다. [검토] 공식 문서의 권고
- [ ] 금지 번호(1~4)는 그대로 둔다. PR #11이 문서 16곳에서 "`CLAUDE.md` 금지 3" 형식으로 가리킨다. [코드]

표에 넣을 규칙과 지금의 강제 수단:

| 규칙 | 근거 | 강제 수단 (H1 시점) |
|---|---|---|
| 금지 1: `.env`와 비밀값을 읽거나 출력하거나 커밋하지 않는다 | 기존 | `.claude/settings.json`의 읽기 거부 |
| 금지 2: 앱 설정을 읽는 명령은 `DATABASE_URL`을 명시하고 `AI_INVEST_SKIP_DOTENV=1`을 둔다 | 기존 | `settings.json`의 확인 요청(`alembic`, `uvicorn`), `tests/conftest.py` |
| 금지 3: 사용자 요청과 챗봇은 리포트 생성을 일으키지 않는다 | 기존 | `test_ai_report_quality_gate.py`, `test_chat_llm.py` [검토] |
| 금지 4: 삭제와 파괴적 git 명령은 승인 없이 하지 않는다 | 기존 | `settings.json`의 확인 요청 |
| `main`에는 PR로만 넣는다. 직접 push는 사용자가 명령할 때만 | [지시] 2026-12-21 | 브랜치 보호(필수 검사 6개), `settings.json`의 `git push` 확인 요청 |
| 스키마, 인증, 스케줄 주기·대상(비용), 결제 연동을 바꾸기 전에 사용자에게 확인한다 | 옛 규칙 9절, 기능 문서 Change Rules 4곳 [검토 9.4]. 사용자가 되살리기로 함 | 없음(판단). 계획 검토 관문이 맡는다 |
| 스키마 변경은 Alembic 리비전으로만 한다 | 사례집 6·8, 기능 문서 2곳 | CI `backend-postgres`의 `alembic check` |
| 계획서 → 독립 검토 → 보고 → 구현 | 기존 | 없음(판단) |
| 버그 수정은 실패하는 테스트를 먼저 쓴다 | 기존 | 없음(판단). 커밋 순서로 확인 |
| `Settings` 필드를 바꾸면 `hermetic.py`를 맞춘다 | 기존 | `test_verify_skill_contract.py` |
| 화면이나 API를 바꾸면 검증 스킬 여정을 같은 PR에서 고친다 | `workstreams` 문서, 스킬이 깨진 채 PR 4개가 통과한 일 | CI `verify-skill` |
| 숫자는 잰 것만 쓴다 | 기존 | 없음(판단) |
| 기록은 문제 → 선택지 → 선택과 이유 → 대가 → 검증 | 기존 | 없음(판단) |

H2가 병합되면 표에 네 줄이 더해진다(5절).

### 4.2 `.claude/rules/pstack-workflow.md`

- [ ] 1절의 "pstack과 다르게 두는 것" 표를 넣는다.
- [ ] 줄기를 동시에 돌릴 때는 줄기마다 git worktree를 쓴다는 줄을 넣는다. [pstack] `playbooks/opening-a-pr.md` "Work from a git worktree off trunk". 한 세션만 돌릴 때는 지금처럼 브랜치로 충분하다.
- [ ] `/deslop`은 `cursor-team-kit` 소속이라 설치돼 있지 않다. 건너뛴다고 적는다. 대신 리뷰 전 `no-comments`와 `unslop`을 쓴다(지금 표에 이미 있음).
- [ ] 일반 원칙은 pstack의 `principle-*` 스킬을 읽어 인용한다는 줄을 넣는다. 이 저장소에 원칙 문서를 따로 두지 않는다.

### 4.3 PR 형식

- [ ] `.github/pull_request_template.md`를 pstack 형식으로 바꾼다. 섹션: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs`, `## Blast Radius`, `## Verification`, `## Rollback`. 빈 섹션은 지운다. 40줄 이내. 내용은 한국어로 쓴다. [pstack] `playbooks/opening-a-pr.md`
- [ ] 체크리스트는 뺀다. 그 다섯 항목 중 "CI 통과"는 브랜치 보호가, "비밀값 없음"은 규칙 표가 맡는다. 나머지는 리뷰에서 본다.
- [ ] 제목은 `type(scope): subject`. scope는 `backend`, `frontend`, `ci`, `docs`, `harness` 중 하나.
- [ ] `docs/process/PR_GUIDE.md`의 2절(흐름)과 4절(제목 형식)을 맞춘다. 5절(학습 기록)은 그대로 둔다.

### 4.4 옛 기능 문서

- [ ] `docs/harness/features/` 10개의 `## Change Rules`를 거둔다. 처리:

| Change Rules의 내용 | 처리 |
|---|---|
| 리포트 생성 금지, 저장된 리포트만 읽기 (4개 문서) | 금지 3과 같다. 옮기지 않는다 |
| 스키마는 Alembic, `create_all`에 기대지 않기 | 4.1의 규칙으로 옮김 |
| 스케줄 주기·대상, 결제 연동, 스키마 변경 전 확인 | 4.1의 규칙으로 옮김 |
| 비밀값·개인정보를 로그·프론트·localStorage에 두지 않기, `httpx` 등의 로그 수준을 올리지 않기 | 금지 1에 "로그와 응답에도 내보내지 않는다"를 더한다. 강제 수단: `test_log_sanitizer.py` [검토] |
| 웹훅 서명 검증과 중복 처리, 엔타이틀먼트는 백엔드가 기준, 소유 확인은 서버에서, 와일드카드 CORS 금지 | 보안 불변식. `CLAUDE.md`가 아니라 줄기 F(보안)의 계획에 "지켜야 할 것"으로 넘긴다. `workstreams-2026-12-21.md`에 목록을 적는다. 테스트가 있는 것은 테스트 이름을 함께 적는다 |
| 기능별 제품 규칙(수신 동의를 꺼도 채널 기록 유지, 알림 본문에 리포트 전문 넣지 않기, 닉네임 규칙 등) | 동결 문서에 그대로 둔다. 머리말이 "제품 규칙은 유효할 수 있으니 그 기능을 고칠 때 읽는다"고 안내한다 |
| "docs/harness 기록을 만들고 이 문서에 링크한다", "새 라우터·디자인 시스템 금지" | 옛 절차다. 옮기지 않는다 |

- [ ] `feature-index.md`와 `features/*.md` 맨 위에 머리말을 넣는다: "이력 문서다. 2026-12-19 이후 코드에 맞춰 갱신하지 않는다. 현재 동작은 코드가 기준이다. 아래 Change Rules 중 제품 규칙은 그 기능을 고칠 때 참고한다."
- [ ] 이 문서들을 현재 기준이라고 부르는 네 곳을 고친다: `CODE_UNDERSTANDING.md:5`, `PROJECT_FUNCTION_DETAIL_SPEC.md:3`, `PROJECT_STRUCTURE_ANALYSIS.md`의 "Feature Documentation Index" 절, `ARCHITECTURE.md`의 "Harness 중심 기능 문서" 절. [검토 9.1-4]
- [ ] `docs/README.md`에 `docs/harness/`가 지금은 계획·기록 보관소라는 한 줄을 넣는다. 폴더 이름은 바꾸지 않는다(기록 193개의 링크 때문).

### 4.5 `superpowers` 끄기

- [ ] `.claude/settings.json`에 `"enabledPlugins": {"superpowers@claude-plugins-official": false}`를 넣는다. 이 프로젝트에서만 꺼진다. 사용자 전역 설정은 건드리지 않는다.
- 이유: 세션 시작마다 "스킬이 1%라도 해당하면 반드시 호출하라"는 지시를 넣고, 자체 계획·디버깅·TDD 스킬이 pstack과 겹친다. [측정] 이 세션의 시작 문맥
- 확인할 것(검토자): 프로젝트 설정의 `false`가 사용자 설정의 `true`를 이기는지. 공식 문서로 확인한다.

### 4.6 H1 검증

- [ ] `CLAUDE.md` 표의 강제 수단마다 그 파일·테스트·CI 작업이 실제로 있는지 `ls`와 `grep`으로 확인한다.
- [ ] 문서의 상대 링크가 모두 열리는지 스크립트로 확인한다.
- [ ] 새 세션을 열어 `superpowers`의 시작 지시가 사라졌는지 확인한다(사용자 확인이 필요하다. 이 세션에서는 볼 수 없다).
- [ ] PR 본문을 새 템플릿으로 쓴다(템플릿의 첫 사용).

## 5. PR H2: 검사

각 검사는 넣기 전에 일부러 실패시켜 본다. [pstack] `correct` "Prove each check fails on a real past mistake"

| # | 규칙 | 검사 | 기존 위반 처리 | 실패 확인 |
|---|---|---|---|---|
| 1 | 설정은 `Settings`에서만 읽는다 | ruff `TID251` `os.getenv`, `os.environ`. 메시지가 고칠 곳(`app.core.config.settings`)을 알려 준다 | `config.py:186`은 줄 예외(부트스트랩). `macro_service.py:30`은 줄 예외 + 고칠 PR. `tests/`, `alembic/`, `scripts/`는 폴더 예외 | `app/`에 `os.getenv` 한 줄을 넣고 ruff가 실패하는지 |
| 2 | 앱 코드에서 `urlopen`을 쓰지 않는다 | ruff `TID251` `urllib.request.urlopen` | `notification_service.py` 3곳에 줄 예외 + PR-7 | 같은 방법 |
| 3 | 시간은 timezone을 붙인다 | ruff `DTZ` | 17곳에 줄 예외 + 고칠 PR(R-05 등). `tests/`의 2곳은 그 자리에서 고칠 수 있으면 고친다 | `datetime.now()` 한 줄 |
| 4 | 라우터(`app/api/*.py`, `app/main.py`)에 DB 세션 호출을 더하지 않는다 | `tests/test_layering.py`: AST로 세고 파일별 기준선과 비교. 늘면 실패, 줄었는데 기준선을 안 내려도 실패 | 기준선: `community.py` 24, `auth.py` 7, `notifications.py` 2, `main.py` 2, `deps.py` 1 [검토]. 구현 때 다시 센다 | 라우터에 `await db.execute(...)` 한 줄 |
| 5 | 테스트는 네트워크를 쓰지 않는다 | `pytest-socket`, `pytest.ini`의 `addopts`에 `--disable-socket --allow-unix-socket` | 없음(지금 241개가 통과) [측정] | 소켓을 여는 테스트 한 개 |

- [ ] 줄 예외의 형식: `# noqa: <규칙>  <이유>, <고칠 PR>`. 사람의 승인은 이 PR의 리뷰가 맡는다.
- [ ] `backend-postgres` 작업이 소켓 차단과 함께 도는지 CI에서 확인하고, 필요하면 그 작업에만 `--allow-hosts`를 준다.
- [ ] `CLAUDE.md` 표에 네 줄(1, 2+5 묶지 않고 각각, 3, 4)을 더하고 강제 수단 칸에 검사 이름을 적는다.
- [ ] 검증: 로컬 `ruff check .`와 `pytest`, CI 6개 작업. 실패 확인 다섯 건의 출력을 학습 기록에 붙인다.

H2에서 하지 않는 것: 프론트의 층 구분 린트(eslint `no-restricted-imports`). 프론트 줄기가 구조를 바꿀 예정이라 그 줄기의 첫 PR에서 정한다. `response_model` 검사와 `detail=str(exc)` 점검은 보안 줄기로 넘긴다.

## 6. 하지 않는 것과 이유

- 원칙 문서(`ENGINEERING_PRINCIPLES.md`)와 작업 규칙 문서(`WORKING_AGREEMENTS.md`): 만들지 않는다. 앞은 pstack과 겹치고 뒤는 이미 있는 내용의 사본이다. [검토 9.1-1, 9.1-2]
- 경로별 규칙 파일(`.claude/rules/`에 `paths`): 지금은 두지 않는다. 폴더별 규칙이 린트 메시지와 테스트 실패로 전달되면 그것으로 충분하다. 문장으로만 남는 폴더별 규칙이 생기면 그때 둔다.
- `/automate-me`로 개인 모드 스킬 만들기: 사용자가 직접 실행하는 명령이다. 원하면 `/pstack:automate-me`로 실행한다.
- 기록 폴더 안의 옛 참조: 고치지 않는다.

## 7. 위험

| 위험 | 대응 |
|---|---|
| 규칙 표가 또 낡는다 | 강제 수단이 있는 규칙은 검사가 지킨다. "없음(판단)"인 줄이 늘면 `correct`로 옮길 후보다. 표는 한 곳뿐이다 |
| 줄 예외 20여 곳이 그대로 남는다 | 예외마다 고칠 PR을 적는다. 그 PR이 예외 줄을 지우지 않으면 `RUF100`(쓰이지 않는 `noqa`)이 잡는다. `RUF100`을 켤지는 검토자가 확인한다 |
| PR 템플릿에서 체크리스트를 빼면 빠뜨리는 것이 생긴다 | CI와 브랜치 보호가 맡는 것만 뺐다. 한 달 뒤 빠진 것이 두 번 나오면 검사로 넣는다 |
| `superpowers`를 꺼서 쓰던 스킬이 사라진다 | 프로젝트 범위에서만 끈다. 한 줄을 지우면 돌아온다 |
| 소켓 차단이 CI의 Postgres 테스트를 막는다 | H2의 CI에서 확인하고 그 작업에만 허용 호스트를 준다 |

## 8. 독립 검토

### 8.1 검토 1: 검사와 설정 (3~5절)

검토자: 내 결론을 받지 않은 `pstack:poteto-agent`(opus, high). 저장소 사본에서 직접 돌려 확인했다. 필수 3건, 권장 9건, 선택 4건. 아래는 계획을 바꾸는 것만 적는다.

**필수**

| # | 계획 | 관찰 | 고침 |
|---|---|---|---|
| 1 | `pytest-socket`을 `requirements-dev.txt`에 넣는다 | CI의 `backend`, `backend-postgres` 작업은 `requirements.txt`만 설치한다. `addopts`에 옵션을 넣으면 `unrecognized arguments`로 실패한다. 로컬에서는 통과하고 CI에서만 깨진다 | `pytest-socket==0.8.1`을 pytest가 있는 `requirements.txt`에 둔다 |
| 2 | Postgres 테스트는 CI에서 확인한다(추정) | 소켓 차단만 두면 asyncpg가 이름을 풀다가 `SocketBlockedError`로 막힌다. `@pytest.mark.allow_hosts(["localhost"])`를 붙이면 연결 시도까지 간다(듣는 포트 없이 흉내 낸 결과). `--allow-unix-socket`을 빼면 129개가 오류다 | `tests/test_postgres_smoke.py`에 마커를 붙인다. `ci.yml`은 고치지 않는다 |
| 3 | 보안 불변식을 줄기 F 인계 문서로 넘긴다 | 그 문서는 어디서도 링크되지 않고, 결제·인증·댓글을 실제로 고치는 줄기 B는 읽지 않는다. 소유 확인과 와일드카드 CORS 금지는 테스트가 없다. `cors_origins()`는 `*`를 그대로 통과시키고 `allow_credentials=True`다 | `CLAUDE.md` 표에 "보안 불변식" 줄을 두고 테스트 이름을 적는다. H2에 테스트 두 개를 더한다: `*`와 모두 허용 정규식 거부, 남의 댓글 수정·삭제는 403 |

**권장 (반영)**

- 규칙 표의 강제 수단을 "있음 / 부분 / 없음"으로 나누고 "부분"이면 무엇이 빠지는지 적는다. 지금 "부분"인 줄: 금지 1(`Read` 도구만 막음), 금지 2(`alembic check`, `python -m uvicorn`은 빠짐), 금지 3(403과 의도 목록만 봄. 새 라우트가 생성 함수를 직접 불러도 통과), `main`에는 PR로만(관리자 우회 가능), Alembic만(시작할 때의 DDL은 못 잡음. `main.py`의 `ALTER TABLE` 12문장과 `create_all`이 현재 위반), 검증 스킬(여정 5개 중 1개만 CI에서 돈다).
- H2에 더한다: 리포트 생성 함수의 호출자가 `ai_service.py` 안에만 있다는 AST 테스트, `alembic/` 밖의 `ALTER TABLE`·`create_all`이 기준선에서 늘지 않는다는 테스트.
- 시간 규칙의 문장을 고친다. 이 저장소의 DB 컬럼 27개 중 25개가 timezone 없는 `DateTime`이고 `app/core/clock.py`의 `utcnow()`가 일부러 naive UTC를 돌려준다. "timezone을 붙인다"가 아니라 "naive 현재 시각을 새로 만들지 않는다. DB에 쓸 값은 `app.core.clock.utcnow()`"다.
- `RUF100`을 켠다. 먼저 `external = ["BLE001"]`을 둔다(켜지지 않은 규칙을 적은 기존 `noqa` 4곳). 예외는 손으로 단다(`--add-noqa`는 기존 이유 문구를 지운다). 형식은 저장소 관례대로 `# noqa: <규칙> - <이유>, <고칠 PR>`(두 칸 공백 뒤 이유는 무효가 될 수 있다).
- `banned-api`는 `os.getenv`, `os.getenvb`, `os.environ`, `os.environb`, `urllib.request`(모듈 전체)로 한다. 폴더 예외는 `tests/**`만 둔다(`alembic/`, `scripts/`는 지금 위반이 0건).
- 라우터 세션 테스트의 계수 규칙: 대상 `app/api/**/*.py`와 `app/main.py`. 세션으로 묶인 이름(`AsyncSession` 주석, `Depends(get_db)` 기본값, `async with ...Session...() as R`)과 `*.db`, `*.session` 속성의 메서드 호출을 센다. 라우터 모듈이 `app.db.session`에서 `get_db`만 가져오는지도 따로 단언한다. 오늘 값: `community.py` 24, `auth.py` 7, `notifications.py` 2, `main.py` 2, `deps.py` 1.
- `superpowers` 끄기는 공식 문서와 실측으로 확인됐다(프로젝트 설정이 사용자 설정을 이긴다. 저장소 루트와 git worktree에서 꺼짐). **`backend/` 같은 하위 폴더에서 세션을 시작하면 적용되지 않는다.** 이때는 `.env` 읽기 거부 규칙도 적용되지 않는다(기존 문제). 확인은 `claude plugin list --json`으로 한다.
- Change Rules 처리 표에서 빠진 규칙을 더한다: 실제 LLM·Google 호출 금지(`pytest-socket`이 강제), 카드번호 저장 금지, 서버 쪽 대화 저장은 개인정보 설계 뒤에, `ENABLE_LLM_CHATBOT` 기본 꺼짐, `/health`는 DB 준비 상태가 아님. "React + Vite + JavaScript 유지"는 스택 결정이라 프론트 줄기 인계로 넘긴다.
- PR 템플릿: `Blast Radius` 첫 줄을 "동작 변화: 없음 / 있음"으로 고정한다(병합된 PR 6건이 모두 이 칸을 채웠다). `Why` 끝에 계획·학습 기록 경로 두 줄. 규칙 표에 "PR마다 학습 기록" 줄. 커밋 제목 표와 템플릿 주석도 함께 고친다. scope 목록에서 `docs`를 뺀다.
- H1을 셋으로 나눈다: H1a(PR 템플릿과 안내서), H1b(Change Rules 거두기와 동결), H1c(`CLAUDE.md` 표, 어댑터 파일, 설정). 링크 검사의 범위는 `records/` 밖이다(안에는 이미 98건이 깨져 있다).
- 금지 번호를 인용하는 곳은 16곳이 아니라 8개 파일 12곳이다. 표로 합쳐도 "금지 1~4" 라벨을 유지한다.
- H2는 다른 줄기가 시작하기 전에 넣는다. 필수 검사가 최신 상태를 요구하므로 뒤에 넣으면 갈라진 브랜치가 새 린트 실패를 만난다.

**확인하지 못한 것**: 실제 Postgres에서 마커가 도는지(CI에서 확인), 하위 에이전트가 플러그인 끄기를 이어받는지, aware 시각을 naive 컬럼에 쓸 때의 오류(추론).

### 8.2 검토 2: 유연성 설계 (1A절)

검토자: 내 결론을 받지 않은 `pstack:poteto-agent`(opus, high). 검토 도중 사용자의 추가 지시("한 하네스에 완전히 종속되지 않고, 하네스의 스킬이 들어오면 그것에 맞춰 작동해야 한다")를 중심 질문으로 전달했다. 임시 복사본에서 어댑터를 지워 보고, 경계 검사 시제품을 돌리고, 설치된 다른 하네스(`superpowers` 7.0.2, Claude Code 기본 스킬)로 두 번째 대응표를 써 봤다.

결론: 층을 나누고 어댑터만 지운다는 방향은 맞다. 그대로 구현하면 두 가지가 사용자 요구를 채우지 못한다.

**필수**

| # | 1A가 한 말 | 관찰 | 고침 |
|---|---|---|---|
| 1 | 어댑터에는 "단계 → 스킬"만 둔다 | **단계 목록 자체가 어댑터 안에 있다**(`pstack-workflow.md:7-15`). 프로젝트 쪽 목록(`PR_GUIDE.md` 2절)에는 실제 앱 검증, PR 전 diff 검토, 설명 단계가 없다. 어댑터를 지우면 그 단계의 정의가 사라진다. `PR_GUIDE.md`는 링크만 걸려 있어 세션에 자동으로 실리지 않는다. 그래서 다른 하네스가 들어오면 그 하네스의 기본값이 이긴다(예: `superpowers`의 계획 스킬은 `docs/superpowers/plans/`에 저장한다) | 프로젝트가 **단계 계약**을 갖는다. `PR_GUIDE.md` 2절을 고정 ID(S1~S10)와 "산출물·증거·위치" 칸이 있는 표로 만들고, `CLAUDE.md`에서 `@docs/process/PR_GUIDE.md`로 가져와 항상 문맥에 실리게 한다. 어댑터는 "S번호 → 그 하네스의 스킬" 행만 갖는다 |
| 2 | `pstack`이라는 이름이 허용 목록 밖에 있으면 CI가 실패한다 | 고정 이름 검사는 하네스를 바꾸면 새 이름을 모르고, 지운 뒤에는 남은 언급을 잡지 못한다(시제품으로 확인) | 이름을 코드가 아니라 데이터에서 읽는다: 어댑터 파일 이름, `HARNESS.md`의 `harness-names:` 줄(지금과 예전), `settings.json`의 `enabledPlugins` 키. 여기에 이름과 무관한 규칙을 더한다: `.claude/rules/` 밖의 파일은 그 안의 특정 파일을 가리키지 않는다. 검사는 `scripts/check_harness_boundary.py`(표준 라이브러리만)에 두고 새 CI 작업 `repo-checks`에서 돈다. 그 작업이 매번 어댑터를 지운 상태로도 검사를 돌린다(지우기 연습의 자동화) |

**단계 계약 (검토자가 저장소의 실제 흐름에서 뽑음)**

| ID | 단계 | 산출물 | 증거·위치 |
|---|---|---|---|
| S1 | 계획 | `docs/harness/records/project/<pr>-plan-<날짜>.md` | 열린 질문은 돌려 본 결과를 붙임 |
| S2 | 계획 독립 검토 | 계획서의 "독립 검토" 절, 사용자 보고 | 검토자에게 작성 맥락을 넘기지 않는다. file:line, 명령 출력, URL |
| S3 | 구현 (버그 수정 / 기능 / 삭제·분리) | 브랜치의 작은 커밋 | 버그 수정은 수정 전 실패와 수정 후 통과 |
| S4 | 로컬 검증 | `ruff`, `pytest`, 일부러 실패시킨 결과 | 기록에 명령과 출력 |
| S5 | 실제 앱 검증 | `verify-ai-invest` 증거. 알림 발송을 건드리면 `verify-notification-delivery`. 화면 PR은 스크린샷 | 스크린샷, API 기록, DB 행 |
| S6 | PR 전 diff 검토 | 지적마다 반영하거나 거절한 이유 | 기록 |
| S7 | PR 열기 | 프로젝트 템플릿을 채운 PR | CI |
| S8 | 리뷰 반영·병합 | `main`에는 PR로만 | 브랜치 보호 |
| S9 | 학습 기록 | `PR_GUIDE.md` 5절 항목 | `records/project/` |
| S10 | 설명 | 사용자에게 쉬운 말로 설명 | 없음 |

**두 번째 어댑터를 써 본 결과 (유연성의 실제 측정)**

| 단계 | pstack | superpowers | Claude Code 기본 | 공백·충돌 |
|---|---|---|---|---|
| S1 | `multi-phase-plan`, `prototype` | `brainstorming`, `writing-plans` | 없음 | 충돌: 저장 위치와 자동 커밋. 프로젝트 지시가 문맥에 있으면 양보한다 |
| S2 | 새 `poteto-agent`, `interrogate` | 사양을 읽는 새 서브에이전트 | 없음 | 일부 공백: 돌려 보는 검토가 아니다 |
| S3 버그 | `bug-fix` + `tdd` | `systematic-debugging` + `test-driven-development` | 없음 | 없음 |
| S3 기능 | `feature` + `architect` | `writing-plans` → `executing-plans` | 없음 | 없음 |
| S3 삭제·분리 | `refactoring` + `blast-radius` | 없음 | `simplify`(일부) | 공백 |
| S4 | `benchmark-checklist` | `verification-before-completion` | 없음 | 없음 |
| S5 | 프로젝트 스킬 | 프로젝트 스킬 | `run` | 없음. 하네스와 무관 |
| S6 | `no-comments`, `interrogate` | `requesting-code-review` | `code-review`, `security-review` | 없음 |
| S7 | `opening-a-pr` | `finishing-a-development-branch` | `ship`(사용자만) | 충돌: 첫 선택지가 로컬 병합이다. "`main`에는 PR로만"과 부딪힌다 |
| S8 | Babysit | `receiving-code-review` | `steward`(사용자만) | 없음 |
| S9 | `technical-writing`, `unslop` | 없음 | 없음 | 공백 |
| S10 | `teach`, `bro` | 없음 | 없음 | 공백 |

단계 계약과 "`main`에는 PR로만"이 문맥에 실려 있으면, 두 번째 하네스를 붙일 때 프로젝트 쪽에서 고칠 것은 없었다. 하네스 쪽은 어댑터 한 파일과 `enabledPlugins` 한 줄이다. 계약이 없는 지금 계획대로라면 위 충돌 두 건을 막을 지시가 문맥에 없다.

**권장 (반영)**

- 살아 있는 문서가 기록 폴더에 있다. `workstreams-2026-12-21.md`(새 세션이 먼저 읽는 인계 문서)와 로드맵의 결정 절은 하네스 이름을 담은 현재 지시다. `docs/process/`로 옮기거나 하네스 이름을 단계 ID로 바꾼다. 기록 폴더 전체를 검사의 허용 목록에 넣지 않는다.
- 어댑터 안에 있던 사용자 규칙 네 가지를 단계 계약으로 옮긴다: 검토자에게 결론을 넘기지 않는다, 단계 순서의 출처, 화면 PR은 스크린샷으로 확인, 알림 발송을 건드리면 정형 검증.
- 메모리에만 있는 프로젝트 규칙(문제 해결 기록을 `docs/troubleshooting/`에 남긴다)을 `CLAUDE.md` 규칙 표로 옮긴다.
- `enabledPlugins`는 어댑터 층이다. 어떤 플러그인을 켜는지가 곧 하네스 선택이다. `HARNESS.md`에 "하네스 = 어댑터 파일 + `enabledPlugins` 줄"로 정의한다.
- 어댑터 첫 줄에 "이 하네스가 설치돼 있지 않으면 이 파일을 무시한다"를 적는다. 지금은 설치가 없는 사람에게 없는 폴더를 열라고 지시한다.
- 지우는 절차를 고친다. 끄기와 제거는 다르다: 어댑터 삭제 → `HARNESS.md`에서 "이전"으로 표시(이름은 남김) → `claude plugin uninstall` → 그 마켓플레이스의 다른 플러그인이 없으면 마켓플레이스 제거 → 개인 규칙 파일 삭제 → 메모리의 하네스 언급 수정. 생성된 검증 스킬과 규칙 표는 프로젝트 자산이라 남긴다.
- 두 하네스를 함께 켜면 우선순위가 정해지지 않는다(공식 문서: 규칙 파일은 합쳐질 뿐 덮어쓰지 않고, 서로 어긋나면 임의로 고를 수 있다). 한 단계 ID는 어댑터 하나만 지명한다. 검사에 S번호가 겹치지 않는지 확인을 더한다. 개인 규칙의 "기본 진입점은 poteto-mode" 문장은 다른 하네스의 어댑터와 부딪히므로 뺀다(개인 설정, 사용자가 정한다).
- 검증 스킬 두 개는 다른 하네스에서 그대로 쓸 수 있다(표준 형식, 모델이 직접 부를 수 있음). pstack에 기댄 곳은 각 한 줄이고 "하네스 어댑터를 본다"로 바꾼다.
- 1A.5의 "스크립트를 옮기는 비용"은 4곳이 아니라 약 12곳이다. 스크립트가 자기 깊이로 저장소 루트를 계산하는 곳이 셋 있다(`env.sh:6`, `seed.py:13`, `serve_backend.py:14`). 지금은 옮기지 않는다.
- 뺄 것: 고정 이름 검사, 손으로 한 번 하는 지우기 연습.

**확인하지 못한 것**: 새 세션에서 `superpowers` 어댑터를 붙였을 때 실제로 프로젝트의 저장 위치를 따르는지(문서와 스킬 문장으로만 판단). 세션 도중 규칙 파일을 지울 때의 동작.

### 8.3 두 검토를 반영한 PR 구성

| PR | 내용 | 확인 |
|---|---|---|
| H1a | 단계 계약(`PR_GUIDE.md` 2절, S1~S10), PR 템플릿과 제목 형식, `CLAUDE.md`의 가져오기 한 줄 | 템플릿의 첫 사용 |
| H1b | 옛 기능 문서의 Change Rules 거두기와 동결, 네 문서 수정, 인계 문서를 `docs/process/`로 | 링크 검사(`records/` 밖) |
| H1c | `CLAUDE.md` 규칙 표(강제 수단: 있음/부분/없음), 어댑터를 S번호 표로, `HARNESS.md`, `enabledPlugins`, 경계 검사와 CI 작업 `repo-checks` | 어댑터를 지운 상태의 검사 통과, `claude plugin list --json` |
| H2 | 린트 3종과 `RUF100`, 라우터 세션 테스트, 네트워크 차단, 리포트 생성 호출자 테스트, DDL 기준선, CORS와 댓글 소유 테스트 | 검사마다 실제 과거 위반으로 실패 확인 |
