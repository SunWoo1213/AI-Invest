# 아키텍처 개선 계획 — 방향을 잡은 과정과 단계별 실행 (2026-12-20)

- 목적: 아키텍처 개선 방향을 **어떻게** 정했는지 남긴다. 지금 구조와 목표 구조, 그 사이의 단계를 파이프라인과 기능 단위로 적는다.
- 이 문서의 초점은 완벽한 답이 아니라 **과정**이다. 선택마다 `문제 → 선택지 → 선택과 이유 → 포기한 것 → 검증` 순서로 쓴다. 면접에서 "왜 그렇게 했나"에 답할 수 있게 하려는 것이다.
- 독자: Python을 알고 Java를 수업 수준으로 아는 주니어 개발자. 낯선 용어는 9절에 풀었다.
- 상태: **계획 문서. 코드는 바꾸지 않았다.** 이미 내린 결정은 다시 열지 않고 설명만 한다.

**2026-12-22 개정.** 아래 표의 절은 뒤의 결정으로 바뀌었다. 바뀐 문장 끝에 "2026-12-22 개정"을 달았다. 원래 문장은 지우지 않았다. 리포트와 시세 수집에 대해서는 오른쪽 칸의 결정이 이 문서보다 앞선다. 약칭: 재구축 계획 = [report-pipeline-rebuild-plan-2026-12-22.md](../harness/records/project/report-pipeline-rebuild-plan-2026-12-22.md), 수집 설계 = [pr-daily-collection-design-2026-12-21.md](../harness/records/project/pr-daily-collection-design-2026-12-21.md), 단계 1 설계서 = [stage1-foundation-design-2026-12-22.md](../harness/records/project/stage1-foundation-design-2026-12-22.md), 점검 기록 = [pipeline-editor-sources-review-2026-12-22.md](../harness/records/project/pipeline-editor-sources-review-2026-12-22.md).

| 이 문서의 절 | 바뀐 것 | 바꾼 결정의 자리 |
|---|---|---|
| 0.2, 3.1, 3.3 | 리포트는 서버에서 만든다. 워커가 리포트 생성도 맡는다 | 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절 |
| 0.2, 0.3, 1.5, 1.6, 1.7, 3.1, 3.3, 3.4의 (3), 4(b), 4(f), 5절, 6.4, 7.1, 7.7, 8절 1번, 10절 | 로컬 리포트 생성기, yfinance, 리포트 ingest API를 쓰지 않는다. 리포트의 입력은 공식 출처에서 하루 한 번 받아 저장한 값이다 | 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다) |
| 4(a)의 목표 단계 4·5번과 데이터 모양 | 가짜 값(`demo_mock`)으로 채우지 않는다. 값이 없으면 "자료 없음"이다 | 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절 |
| 3.3, 3.4의 (1), 4(a), 4(d), 6.8, 7.2 | 시세의 표는 `market_quotes`가 아니라 `market_observations`이고, 수집 기록은 `collection_runs`다. `market_news` 대신 발표와 공시를 저장하고 그 표의 이름은 단계 2의 설계서에서 정한다 | 수집 설계 10.6과 11.4의 D1, 재구축 계획 3.2와 5절 |

## 읽는 법

### 입력 문서

| 약칭 | 파일 | 이 문서에서 쓰는 곳 |
|---|---|---|
| 결정서 | [ARCHITECTURE_DECISION_2026-12-19.md](ARCHITECTURE_DECISION_2026-12-19.md) | 구성요소 점수, 메모리·비용, A/B 비교, 7절 결정 |
| 해결 계획 | [issue-remediation-plan-2026-12-19.md](../harness/records/project/issue-remediation-plan-2026-12-19.md) | PR 목록, 4-1·4-2·4-3절 결정, 6절 승인 |
| 가이드 | [PROJECT_GUIDE.md](PROJECT_GUIDE.md) | 지금 흐름(2절), 데이터 모델(4절), 설정(5절), 함정(7절) |
| 점검 | [FEATURE_AUDIT_2026-12-19.md](FEATURE_AUDIT_2026-12-19.md) | 지금 실제로 되는 것과 안 되는 것 |
| API | [API_REFERENCE.md](API_REFERENCE.md) | 엔드포인트 41개의 현재 계약 |
| 분석 | [FUNCTION_LEVEL_ANALYSIS.md](FUNCTION_LEVEL_ANALYSIS.md) | 문제 ID(`C-`, `M-`, `R-`, `H-`, `N-`, `B-`, `F-`) |

### 표기

| 표기 | 뜻 |
|---|---|
| **[결정]** | 사용자가 이미 정했다. 다시 열지 않는다 |
| **[출처: 약칭 절]** | 위 문서에 근거가 있다 |
| **[코드]** | 이 문서를 쓰며 코드를 열어 확인했다. 위치를 함께 적는다 |
| **[제안]** | 이 문서가 처음 내놓는 설계다. 아직 승인되지 않았다 |
| **[추정]** | 근거가 없는 어림이다. 결정 근거로 쓰지 않는다 |
| **[미확인]** | 확인해야 하는데 아직 하지 않았다 |
| **[미정]** | 사용자가 아직 정하지 않았다 |

- 코드 줄 번호는 2026-12-19~20 작업 트리 기준이다. 지금 PR-0이 진행 중이라 줄 번호가 밀릴 수 있다. 그래서 가능하면 문제 ID로 가리킨다.
- 문서끼리 다르면 코드를 따른다. 다른 곳은 본문에 "문서 불일치"로 적고 10절에 모았다.

---

## 0. 요약

### 0.1 지금

- FastAPI 프로세스 **하나**가 모든 일을 한다. 요청 처리, 스케줄러, 시세 캐시, 리포트 생성(LangGraph + OpenAI), 알림 발송이 한 이벤트 루프에 있다 [출처: 가이드 1.2].
- 시세 캐시는 프로세스 메모리다. 재시작하면 `/api/market/prices`가 `{}`다 [출처: 가이드 7.1, M-15].
- 리포트 게이트가 LLM 출력을 근거로 삼고, 폴백 저장본도 `pass`로 기록한다 [출처: 분석 R-01~R-03].
- 가격·뉴스 알림은 코드는 있지만 스케줄에 연결되지 않았다. 앱 내 알림을 볼 화면도 없다 [출처: 점검 6·7절, N-07].
- JWT는 7일짜리이고 localStorage에 있다. 폐기할 수 없다 [출처: C-04, F-04].
- DB는 Supabase, 백엔드 호스트는 Render다 [출처: 결정서 2.6, 분석 R-05의 "UTC 호스트(Render)"].

### 0.2 목표 (A)

- **API 프로세스**는 요청만 처리한다. 리포트를 만들지 않는다.
- **워커 프로세스**는 시세·뉴스 수집, 알림 규칙 평가, 다이제스트, 발송을 한다.
- **로컬 리포트 생성기**는 개발자 노트북에서 yfinance + OpenAI로 리포트를 만든다 [결정]. (**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).)
- 세 프로세스의 접점은 **Postgres 하나**다 [결정].
- 배포는 서울 리전 EC2 한 대. Postgres는 같은 EC2의 컨테이너이고 매일 S3에 백업한다. 프론트는 같은 EC2의 Caddy가 구매한 도메인으로 서빙한다 [결정].
- A가 돌아간 뒤 API만 Spring Boot로 바꾸는 B로 갈지 다시 정한다 [결정].

### 0.3 단계 한 장

```mermaid
flowchart LR
  P0[PR-0 코드 삭제] --> CI[PR-CI 테스트 자동화]
  CI --> G2[PR-1 시세 / PR-2 알림·결제·인증 / PR-3 챗봇·커뮤니티 / PR-3b 스키마]
  G2 --> G3[PR-4 리포트 게이트+yfinance / PR-5a 출처 / PR-5b 품질 배지]
  G3 --> G4[PR-6 프론트 상태·오류]
  G4 --> G5[PR-7 발송 동시성 → PR-9 가격·뉴스 알림 → PR-10 알림함]
  G5 --> G6[PR-11 refresh 토큰·rate limit]
  G6 --> G7[PR-12 로컬 compose에서 API·워커 분리]
  G7 --> INF[인프라: Terraform·EC2·배포·백업·관측]
  INF --> DEC{B 결정 지점}
  DEC -->|예| B[Spring Boot API로 전환]
  DEC -->|아니오| A3[A에서 마무리]
  P8[PR-8 승인된 삭제] -.독립.-> G7
```

| 단계 | 한 줄 | 엔터프라이즈 항목 [출처: 해결 계획 4-3] |
|---|---|---|
| 1 | PR-0 죽은 코드 삭제 → PR-CI GitHub Actions | 테스트·CI |
| 2 | PR-1 · PR-2 · PR-3 · PR-3b 정확성 버그와 스키마 추가 | 정확성 |
| 3 | PR-4 · PR-5a · PR-5b 리포트 게이트, 출처, 품질 배지 | AI 품질 |
| 4 | PR-6 프론트 상태·오류 + Vitest | 프론트 품질 |
| 5 | PR-7 → PR-9 → PR-10 발송 동시성, 가격·뉴스 알림, 알림함 | 기능 완성 |
| 6 | PR-11 refresh 토큰, rate limit | 보안·인증 |
| 7 | PR-12 API·워커 분리, 캐시를 Postgres로, 구조화 로그·지표 | 구조·관측 |
| 이후 | 인프라, 그 뒤 B 결정 | 인프라 |

---

## 1. 방향을 어떻게 잡았나

방향은 한 번에 정해지지 않았다. 목표를 적고, 코드를 분석하고, 분석에서 나온 사실로 선택지를 좁혔다. 이 절은 그 사슬을 순서대로 적는다.

### 1.1 출발점: 무엇을 원했나

| 목표 | 구체적인 뜻 | 근거 |
|---|---|---|
| 데이터 출처 추적 | 화면의 숫자가 어디서 왔고 언제 값인지 말할 수 있어야 한다. 가짜 값과 진짜 값을 구분해야 한다 | 점검 14절 3위(F-01, M-04), 해결 계획 PR-5a |
| 백엔드와 AI의 역할 분리 | 요청을 받는 서버와 LLM을 돌리는 배치가 섞이지 않아야 한다 | 결정서 1.2 R1·R3 |
| 엔터프라이즈 완성도 | ① 테스트·CI/CD ② 보안·인증 ③ 관측·운영 ④ 인프라·배포를 같은 비중으로 | 결정서 1.3 |
| 목표 직무 4개 | Java/Spring 백엔드, Python 백엔드, AI/LLM 엔지니어, DevOps/클라우드를 같은 비중으로 | 결정서 1.3 |

- 네 직무를 같은 비중으로 둔 것이 이후 모든 선택에 영향을 줬다. 특히 1.4절(A 먼저, B는 나중)이 여기서 나온다.
- 운영 인력은 1명이다. 사용자가 PR마다 설명할 수 있어야 한다 [출처: 결정서 1.3]. 그래서 "가장 좋은 기술"보다 "설명할 수 있는 기술"을 고른 곳이 많다.

### 1.2 분석이 찾은 것

분석은 115건의 문제를 찾았다 [출처: 해결 계획 머리말]. 그중 구조에서 나온 것을 다섯 묶음으로 정리했다.

| 묶음 | 사실 | 문제 ID |
|---|---|---|
| 한 프로세스가 모든 일을 한다 | 라우터, APScheduler, 메모리 캐시, LangGraph가 같은 프로세스·같은 이벤트 루프에 있다 | C-08, 가이드 1.2 |
| 캐시가 메모리에 있다 | `core/cache.py`의 `market_cache`와 `price_providers.py`의 모듈 dict. 재시작하면 비고, 프로세스가 둘이면 갈라진다 | M-15, 가이드 7.1 |
| 스케줄러가 프로세스 안에 있다 | 프로세스를 늘리면 잡도 그만큼 돈다. 리포트 LLM 비용과 다이제스트가 중복된다. 발송 잡 셋이 같은 행을 집을 수 있다 | R-06, N-04, 가이드 7.1 |
| 리포트 게이트가 샌다 | 숫자 게이트가 LLM 출력(`structured_facts`)을 근거로 쓰고, 정성 게이트가 risk 노드 문구로 통과하고, 폴백 저장본이 `pass`가 된다 | R-01, R-02, R-03 |
| 알림이 연결되지 않았다 | 가격·뉴스 평가 함수가 스케줄에 없다. `daily_digest_enabled`·조용한 시간이 발송을 막지 않는다. 앱 내 알림 화면이 없다 | N-07, N-08, 점검 12절 |

- 다섯 묶음 중 셋(앞의 셋)은 "한 프로세스"에서 나온다. 그래서 결정서는 "지금 문제는 프레임워크가 아니라 구조다"라고 결론지었다 [출처: 결정서 0절].
- 나머지 둘(게이트, 알림)은 구조와 무관한 로직 문제다. 어떤 프레임워크로 가도 남는다.

### 1.3 왜 "프레임워크보다 구조 먼저"인가

**문제.** Java/Spring 직무 근거가 0이다 [출처: 결정서 1.3]. 당장 Spring으로 다시 쓰고 싶은 유혹이 있다. 그런데 1.2절의 문제 대부분은 프레임워크를 바꿔도 그대로 옮겨 간다.

**선택지.**

| 안 | 내용 |
|---|---|
| ① 지금 Spring으로 재작성 | FastAPI를 버리고 엔드포인트 약 38개를 Java로 다시 쓴다 [출처: 결정서 4.3] |
| ② 구조를 먼저 나누고, 프레임워크는 나중에 | 지금 코드에서 API·워커를 나누고 공유 상태를 DB로 옮긴다. 그 뒤 API만 바꿀지 정한다 |
| ③ 구조는 그대로, 버그만 고친다 | 115건을 고치되 한 프로세스 구조를 유지한다 |

**선택과 이유.** ②.
- 한 프로세스 구조를 Java로 옮기면 메모리 캐시·프로세스 내 스케줄러 문제가 Spring의 `@Scheduled`와 static 캐시로 그대로 옮겨진다 [추정]. 언어를 바꿔도 R1·R2 요구(결정서 1.2)가 풀리지 않는다.
- 구조를 먼저 나누면 워커(Python)가 독립 프로세스가 된다. 그러면 API를 바꿀 때 바꿀 면적이 API만으로 줄어든다.
- 프로세스 분리 점수: 모놀리스 18, API + 워커 31 [출처: 결정서 2.3, 점수는 판단]. 차이가 이 표에서 가장 크다.

**포기한 것.**
- ①의 "빨리 Java 근거를 만든다". Java 근거는 B 결정 지점까지 미뤄진다.
- ③의 "가장 적은 작업". 대신 분리 작업(PR-12)과 인프라가 더해진다.

**검증.** PR-12 종료 조건으로 확인한다. API를 재시작해도 `/api/market/prices`가 비지 않는다. 워커를 멈추면 `/health/ready`가 실패한다 [출처: 결정서 5절 Phase 2 검증].

### 1.4 왜 A 먼저, B는 나중인가

**문제.** 네 직무를 같은 비중으로 두면 B(Spring API + Python 워커)가 낫다. A는 Java/Spring 칸을 비운다 [출처: 결정서 4.6]. 그런데 B는 테스트 78~106개, 엔드포인트 약 38개 재작성과 Java 학습이 든다 [출처: 결정서 4.3].

**선택지.**

| 안 | 내용 |
|---|---|
| A만 | FastAPI API + Python 워커에서 끝낸다 |
| B 바로 | 분리와 Spring 전환을 동시에 한다 |
| A 먼저, 그 뒤 B 결정 | A를 끝까지 만들고 AWS에서 돌린 뒤 B로 갈지 정한다 |

**선택과 이유.** A 먼저 [결정].
- A는 B의 앞부분이다. 워커 분리, 배포, IaC, CI/CD, 관측은 B에서도 그대로 남는다 [출처: 결정서 0절].
- A가 돌면 B로 가지 않아도 사이트는 완성 상태다 [출처: 결정서 4.6]. 중간에 멈춰도 결과물이 남는다.
- B의 가장 큰 위험은 "사용자가 Java 코드를 설명하지 못한다"이다 [출처: 결정서 4.4]. A를 먼저 하면 구조 개념(outbox, 임대, 멱등)을 익숙한 Python으로 먼저 배운다. B에서는 같은 개념을 언어만 바꿔 설명하면 된다.
- 메모리도 맞는다. `t4g.small`(2 GiB)에서 A는 약 700~1,100 MiB, B는 약 900~1,350 MiB다 [출처: 결정서 3.3, 일부 추정 포함].

**포기한 것.**
- PR-2·PR-7의 API 쪽 Python 코드는 B로 가면 버려진다. 규칙과 테스트만 명세로 남는다 [출처: 결정서 4.5]. 지금 사용자 피해가 있어서 그래도 한다.
- 두 번 만드는 비용. refresh 토큰을 A에서 만들면 B에서 Spring Security로 다시 만든다(10절 불일치 3 참고).

**검증.** B 결정 지점에서 두 가지를 본다 [출처: 결정서 7절 질문 1].
- A가 AWS에서 돈다(인프라 단계 종료 조건).
- 사용자가 A의 PR들을 스스로 설명할 수 있다.

### 1.5 왜 리포트는 로컬 yfinance로 만드나

(**2026-12-22 개정:** 이 절의 선택은 바뀌었다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절. 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).)

**문제.**
- 배포 환경에서 유료·쿼터 API(FMP 하루 180회 등)를 리포트 생성에 쓰면 비용과 쿼터가 문제다 [출처: 해결 계획 4-1, 결정서 1.1 W4].
- 미국 주식이 아닌 자산은 provider 구조화 값이 비어 있다. 그래서 숫자 게이트를 엄격하게(R-03) 하면 거시 숫자가 모두 "근거 없음"이 된다 [출처: 해결 계획 PR-4 단계 3].
- 리포트 생성은 그래프 1회에 평균 83초가 걸린다 [출처: 분석 R-10 "측정 평균 83초"]. 웹 프로세스 안에서 돌기엔 길다.

**선택지.**

| 안 | 내용 |
|---|---|
| 서버 스케줄러 유지 | 지금처럼 배포 서버가 6시간마다 만든다 |
| 서버 워커로 이동 | 배포 워커가 만든다. LLM 키와 LangGraph가 서버에 있다 |
| 로컬 생성 | 개발자 노트북에서 yfinance + OpenAI로 만들고 배포 DB에 넣는다 |

**선택과 이유.** 로컬 생성 [결정: 해결 계획 4-1].
- 시세 데이터 비용이 0이 된다. LLM(OpenAI) 비용은 그대로 남는다 [출처: 해결 계획 4-1].
- yfinance는 지수(`^GSPC`, `^KS11`), 금리(`^TNX`), 원자재(`GC=F`), 환율(`KRW=X`), 코인(`BTC-USD`), 국내 주식(`005930.KS`)을 한 인터페이스로 준다. 이것으로 결정적 `report_facts`를 채우면 R-03(LLM 출력을 근거에서 빼기)을 해도 숫자 근거가 남는다 [출처: 해결 계획 4-1]. (**2026-12-22 개정:** 미국 지수는 뺐고 yfinance를 쓰지 않는다. 가격은 공식 출처에서 받는다. 근거: 재구축 계획 1절 2·3·16번.)
- 배포 서버에 LangGraph와 LLM 키가 없어도 된다(R3) [출처: 결정서 1.2]. 서버 메모리 예산에서 리포트 생성기(최대 RSS 122 MiB [측정])가 빠진다 [출처: 결정서 3.2].
- 사용자가 리포트 생성을 일으키는 경로는 지금도 없고 앞으로도 없다 [결정, 출처: 가이드 7.4].

**포기한 것.**
- 완전 자동화. 노트북이 꺼져 있으면 리포트가 갱신되지 않는다. 리포트가 낡는다 [출처: 결정서 1.1 W7 "실패하면"].
- yfinance는 Yahoo의 비공식 클라이언트다. 원시 시계열을 공개 사이트에 그대로 재배포하면 약관 위반 소지가 있다 [추정: 법률 검토 아님, 출처: 해결 계획 4-1]. 그래서 리포트에는 요약·해석과 출처 표기("데이터: Yahoo Finance via yfinance", 기준 시각)만 싣는다.
- yfinance 형식·요청 제한은 예고 없이 바뀐다. 수집 실패는 리포트 차단으로 이어지게 둔다. 0이나 빈 값으로 통과시키지 않는다 [출처: 해결 계획 4-1].

**검증.**
- PR-4의 자산군별 통과/차단 표 4벌(기준선, M-08 후, R-03 후, R-02 후) [출처: 해결 계획 PR-4 결과].
- yfinance로 채운 `report_facts`에서 비미국 자산의 숫자 근거가 비지 않는다 [제안: PR-4 단계 0의 단위 테스트].
- 리포트 응답에 원시 시계열 필드가 없다 [제안: 응답 계약 테스트].

### 1.6 왜 인프라는 마지막인가

**문제.** 결정서 5절은 Phase 2에서 "구조 분리 + 배포"를 한 번에 하라고 권했다. 그런데 AWS 무료 플랜은 가입 후 6개월 또는 크레딧 소진 중 먼저 오는 때에 끝난다 [출처: 결정서 1.4]. 코드가 준비되지 않은 상태에서 계정을 열면 시계가 먼저 돈다.

**선택지.**

| 안 | 내용 |
|---|---|
| 인프라 먼저 | 지금 코드를 그대로 EC2에 올리고 고친다 |
| 분리와 인프라 동시 | 결정서 5절 Phase 2 |
| 코드 단계를 끝낸 뒤 인프라 | 해결 계획 4-3 |

**선택과 이유.** 코드 단계를 끝낸 뒤 인프라 [결정: 해결 계획 4-3].
- 무료 플랜 6개월을 코드가 완성된 상태에서 쓴다. 디버깅에 크레딧을 쓰지 않는다.
- 지금 구조를 그대로 올리면 메모리 캐시·프로세스 내 스케줄러를 운영에서 다시 겪는다. 1.3절의 이유가 여기에도 적용된다.
- PR-12까지 로컬 `docker compose`로 API·워커·Postgres를 나눠 두면, 인프라 단계는 "같은 compose를 EC2에서 돌리기"로 좁혀진다.
- 리포트 적재 방식(ingest API vs SSM 터널, 3.4절)은 배포 DB가 생길 때 필요하다. 인프라를 뒤로 미루면 이 결정도 그때까지 미뤄도 된다. 코드 단계에서는 로컬 생성기가 로컬 Postgres에 바로 쓴다.

**포기한 것.**
- 운영 환경에서만 드러나는 문제(arm64 빌드, 실제 메모리, TLS)를 늦게 발견한다. 결정서는 arm64 이미지에서 `requirements.txt` 전체가 설치되는 것을 확인했다 [측정, 출처: 결정서 2.9]. 그래도 실기기 메모리는 인프라 단계에서 다시 잰다.
- DevOps 직무 근거가 늦게 생긴다.

**검증.** 인프라 단계 진입 조건을 "PR-12 종료 조건 통과"로 둔다(6절).

### 1.7 왜 Postgres가 유일한 접점인가

**문제.** API, 워커, 로컬 생성기가 서로 데이터를 넘겨야 한다. 시세 캐시, 발송 대기열, 챗봇 사용량, 리포트가 대상이다.

**선택지.** Postgres 테이블 / Redis / SQS [출처: 결정서 2.4·2.5].

**선택과 이유.** Postgres 테이블 [결정].
- 쓰는 쪽과 읽는 쪽이 이미 같은 DB를 본다. 공유 상태를 한 곳에 둔다 [출처: 결정서 2.4].
- 메시지가 분당 수십 건 이하다 [추정, 출처: 결정서 2.4]. `FOR UPDATE SKIP LOCKED`로 대기열을 만들 수 있다.
- Redis는 프로세스와 메모리가 하나 더 든다. SQS는 로컬에서 흉내 낼 장치가 하나 더 든다 [출처: 결정서 2.4].

**포기한 것.** "Redis를 써 봤다"는 키워드. 필요가 생기면(예: 다중 인스턴스 rate limit) 그때 넣는다 [출처: 결정서 2.5].

**검증.** PR-7의 Postgres 동시성 테스트. 발송 태스크 2개가 이벤트 20건을 각각 정확히 1회 보낸다 [출처: 해결 계획 PR-7].

---

## 2. 현재 아키텍처

### 2.1 런타임

```
브라우저 (React + Vite SPA, Vercel 설정 파일 있음: frontend/vercel.json)
  │  axios apiClient, Authorization: Bearer <JWT 7일>  (localStorage)
  ▼
FastAPI 프로세스 1개 (backend/app/main.py)  ── 호스트: Render [출처: 분석 R-05]
  ├─ 라우터 7개 + main.py 직접 라우트 8개 = 엔드포인트 41개
  ├─ APScheduler (같은 프로세스, 같은 이벤트 루프)
  │    ├─ update_prices_task      5분      → market_cache["prices"]
  │    ├─ update_news_task        60분     → market_cache["news"]
  │    ├─ generate_daily_reports  6시간    → LangGraph → OpenAI → ai_reports
  │    ├─ notification_digest_*   09:00,13:00,18:00 (Asia/Seoul)
  │    └─ notification_delivery   1분      → Telegram, Gmail (동기 urlopen)
  ├─ 메모리 캐시: core/cache.py market_cache, price_providers.py 모듈 dict
  └─ LangGraph 노드 (동기 함수, _run_async로 비동기 호출을 감쌈)
  │
  ├─ PostgreSQL (Supabase Free) via SQLAlchemy async + asyncpg
  └─ 외부: Finnhub, FMP, CoinGecko, FRED, ECOS, data.go.kr, open.er-api, 네이버,
          DuckDuckGo, OpenAI, Google OAuth, Gmail API, Telegram Bot API, Toss
```

근거: 가이드 1.2, 설정 기본값은 가이드 5절. `AsyncIOScheduler` 생성과 `add_job` 5곳은 [코드: `main.py:186-276`].

### 2.2 구체적인 실패 모드

| # | 실패 모드 | 어떻게 일어나나 | 위치·ID |
|---|---|---|---|
| 1 | 재시작 직후 시세가 빈다 | 캐시가 메모리라 워밍업이 끝날 때까지 `/api/market/prices`가 `{}` | M-15, 가이드 7.1, [코드: `core/cache.py` 전체가 dict] |
| 2 | 프로세스를 늘리면 일이 두 배 | 잡이 프로세스 수만큼 돈다. 리포트 LLM 비용과 다이제스트가 중복 | C-08, R-06 |
| 3 | 같은 알림이 두 번 나갈 수 있다 | `send_pending_notifications`가 잠금 없이 읽고 배치 끝에 한 번 커밋. 다이제스트 잡, 1분 잡, `/test` 요청이 같은 행을 집는다 | N-04, N-05 |
| 4 | 외부가 느리면 서버 전체가 멈춘다 | async 함수 안에서 동기 `urlopen`(8초) 3곳, 동기 Google 토큰 검증 | N-03, C-02 |
| 5 | 가격이 0으로 고정된다 | 공급자가 0을 예외 없이 돌려주고 12시간 캐시. 직전 값 유지가 걸리지 않음 | M-02, M-05, M-07 |
| 6 | 가짜 값이 진짜처럼 보인다 | live 목록 밖 티커는 mock인데 응답·화면에 표시가 없다 | F-01, M-04, 가이드 7.3 |
| 7 | 실패한 뉴스 조회가 "fresh"로 보인다 | latest-context가 공급자 실패에도 `source_status: fresh` | 점검 10절(NEW), M-10 |
| 8 | 검증 안 된 리포트가 `pass`로 저장된다 | 폴백 정제 뒤 `is_pass=True`. 편집장 LLM을 거치지 않음 | R-01, [코드: `ai_service.py:689`가 `"pass" if is_pass`] |
| 9 | 게이트가 LLM 출력으로 LLM 출력을 검증한다 | 숫자 허용 집합에 `structured_facts`, 정성 근거에 risk 노드 문구 | R-02, R-03 |
| 10 | 리포트 실패가 기록되지 않는다 | 실패는 로그만. 비용·사유를 모른다 | R-11 |
| 11 | 알림 토글이 거짓말을 한다 | `daily_digest_enabled` OFF여도 발송, 조용한 시간 무시, 가격·뉴스·리포트 토글은 평가 함수가 스케줄에 없음 | N-07, N-08, 점검 12절 |
| 12 | 앱 내 알림이 사라진다 | `in_app` 이벤트가 바로 `sent`가 되지만 보여 주는 화면이 없다 | 점검 7절(NEW) |
| 13 | 토큰 유출에 대응할 수 없다 | 7일 JWT, 폐기 API 없음, localStorage | C-04, F-04 |
| 14 | 스키마 소스가 넷이다 | Alembic, `create_all`, 런타임 ALTER, `REQUIRED_*` 검사 목록 | C-05 |
| 15 | 동시 INSERT가 500이 된다 | 좋아요·신고·즐겨찾기·Asset 생성이 SELECT 후 INSERT | H-01, C-10, H-12, N-09, N-12 |
| 16 | 다른 자산 리포트가 보인다 | `reportRequestCacheRef`와 티커별로 나뉘지 않은 `report` 상태 | F-02 |
| 17 | 챗봇 비용 상한이 없다 | rate limit grep 0건. LLM 경로는 메시지마다 OpenAI 1회 | H-04 |
| 18 | 웹훅 재전송이 처리되지 않는다 | `failed` 이벤트의 재전송을 중복으로 본다. 모든 `IntegrityError`를 중복으로 본다 | B-03, B-04 |
| 19 | 결제가 데모뿐이다 | Toss billing-key 확정이 항상 501 | B-06, 가이드 7.6 |

---

## 3. 목표 아키텍처

### 3.1 A의 구성도

```mermaid
flowchart TB
  subgraph Laptop[개발자 노트북]
    GEN[리포트 생성기 CLI<br/>python -m app.jobs.generate_reports<br/>yfinance + LangGraph + OpenAI]
  end

  subgraph EC2[EC2 t4g.small, ap-northeast-2, docker compose]
    CADDY[Caddy<br/>TLS, 정적 프론트, /api 프록시]
    API[API 프로세스<br/>FastAPI, ENABLE_SCHEDULER=false]
    WORKER[워커 프로세스<br/>python -m app.worker<br/>APScheduler 1개]
    PG[(Postgres 15 컨테이너)]
  end

  USER[브라우저] -->|HTTPS 같은 출처| CADDY
  CADDY -->|/api/*| API
  API -->|읽기·사용자 쓰기| PG
  WORKER -->|시세·뉴스 쓰기, outbox 처리| PG
  WORKER -->|Finnhub, FMP, CoinGecko, FRED, ECOS, data.go.kr ...| EXT[외부 데이터]
  WORKER -->|Telegram, Gmail| MSG[발송 채널]
  API -->|챗봇만| OAI[OpenAI]
  GEN -->|적재 경로: 3.4절, ingest API| PG
  GEN --> YF[Yahoo via yfinance]
  GEN --> OAI
  PG -->|pg_dump 매일| S3[(S3 백업)]
```

- 근거: 결정서 2.14(권장 조합), 해결 계획 4-1·4-3, 결정서 7절 결정 3·4·6.
- 워커는 리포트를 만들지 않는다(R3) [출처: 결정서 2.3]. (**2026-12-22 개정:** 워커가 리포트를 만든다. 위 그림의 `개발자 노트북` 묶음(`GEN`), `YF`, ingest 적재 선은 쓰이지 않는다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절.)
- 챗봇 LLM 호출은 API에 남는다. 요청 1회에 LLM 1회이고 일일 상한이 있다 [출처: 결정서 1.1 W8].

### 3.2 B의 차이

```
A                                   B
─────────────────────────────────   ─────────────────────────────────
API: FastAPI (Python)               API: Spring Boot (Java)
스키마 소유자: Alembic              스키마 소유자: Flyway (워커는 마이그레이션 안 함)
인증: FastAPI 의존성 + 자체 구현     인증: Spring Security 필터 체인 + Resource Server
테스트: pytest + httpx              테스트: Gradle + Testcontainers + 같은 HTTP 계약 테스트
챗봇: Python                        챗봇: Java로 옮김 [출처: 결정서 7절 질문 7 권장]
워커·생성기·Postgres·Caddy·인프라: 같다
```

- 근거: 결정서 4.1·4.5, 7절 질문 7·8.
- 바뀌지 않는 것이 더 많다. 그래서 A를 먼저 해도 버려지는 것이 적다(1.4절).
- 전환은 한 번에 한다. 운영에서 두 API를 함께 돌리지 않는다. 계약 테스트가 모두 통과하면 Caddy 대상을 바꾸고 같은 물결에 FastAPI API 코드를 지운다 [출처: 결정서 4.4·5절 Phase 3b].

### 3.3 프로세스 경계와 소유권

| 프로세스 | 어디서 | 소유하는 테이블 (쓰기) | 읽는 테이블 | 정기 작업 | 외부 호출 |
|---|---|---|---|---|---|
| API | EC2 컨테이너 | `users`, `refresh_tokens`[제안: PR-11], `user_favorite_assets`, `comments`, `comment_likes`, `comment_reports`, `notification_preferences`, `notification_channel_connections`, `subscriptions`, `billing_events`, `chat_usage_daily`, `notification_events`(welcome·test 이벤트 생성과 `read_at`) | 전부 | 없음 (`ENABLE_SCHEDULER=false`) | Google ID 토큰 검증, OpenAI(챗봇), Toss(결제) |
| 워커 | EC2 컨테이너 | `market_quotes`, `market_news`[출처: 결정서 2.5], `asset_notification_snapshots`, `notification_events`(digest·price·news 생성, 상태 전이), `worker_heartbeats`[출처: 결정서 2.12] | `user_favorite_assets`, `notification_preferences`, `notification_channel_connections`, `subscriptions`, `ai_reports` | 시세 5분, 뉴스 60분, 알림 평가 10분, 다이제스트 cron, 발송 1분 | 시세·뉴스 공급자, Telegram, Gmail |
| 로컬 생성기 | 노트북 | `ai_reports`, `assets`(대상 자산 행) | 직전 리포트 | 없음 (사람이 실행) | Yahoo(yfinance), OpenAI (**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).) |
| Postgres | EC2 컨테이너 | — | — | — | — |
| Caddy | EC2 컨테이너 | — | — | — | Let's Encrypt 인증서 발급 [추정: Caddy 자동 TLS, 출처: 결정서 6절 "가정"] |

- 한 테이블의 행 상태를 두 프로세스가 바꾸는 곳은 `notification_events` 하나다. API는 행을 만들고 `read_at`만 바꾼다. 상태(`pending → sending → sent/failed`)는 워커만 바꾼다 [제안]. 이렇게 쓰는 쪽을 나누면 경합 지점이 하나로 준다.
- 스키마 마이그레이션은 한 곳에서만 한다. A는 Alembic, B는 Flyway다. 워커와 생성기는 마이그레이션을 하지 않는다 [출처: 결정서 4.4·7절 질문 8].

### 3.4 통신 방법

세 가지 길이 있다.

#### (1) DB 테이블 읽기·쓰기

- 워커가 `market_quotes`에 쓰고 API가 읽는다. API는 외부 공급자를 부르지 않는다 [출처: 결정서 2.5, 해결 계획 5절].
- 신선도는 행의 `as_of`로 판단한다. 낡았다고 API가 다시 수집하지 않는다. 화면에 기준 시각을 보여 준다.

#### (2) outbox 대기열 (`notification_events` + `SKIP LOCKED`)

```mermaid
stateDiagram-v2
  [*] --> pending: 이벤트 생성 (API 또는 워커)
  pending --> sending: SKIP LOCKED로 1건 집음, attempts+1, 임대 2분
  sending --> sent: 발송 성공
  sending --> pending: 발송 실패, 재시도 남음, 백오프
  sending --> sending: 임대 만료 후 다시 집음
  sending --> failed: attempts 상한 도달
  pending --> sent: in_app 채널은 생성 즉시 sent
```

- 근거: 해결 계획 PR-7 N-04, 결정서 2.4. 상태값은 A·B가 같다.
- 의미는 **최소 한 번 발송**이다. 발송 직후 프로세스가 죽으면 한 번 중복될 수 있다 [출처: 해결 계획 PR-7].
- attempts 상한은 지금 코드가 3이고 계획이 5다. 8절 열린 결정 5를 본다.

#### (3) 리포트 적재 경로 — **결정(2026-12-20): 인증된 멱등 ingest API**

(**2026-12-22 개정:** 리포트를 서버에서 만들므로 로컬 생성기도 이 적재 경로도 쓰이지 않는다. 근거: 재구축 계획 1절 8번.)

로컬 생성기가 배포 DB에 리포트를 넣는 방법이다. 결정서 7절 질문 2는 보류 상태다. 사용자가 두 방식의 원리 설명을 요청했다 [출처: 결정서 7절]. 그래서 여기서는 둘을 나란히 놓는다.

```
ⓐ 인증된 ingest API                          ⓑ SSM 포트 포워딩 + 쓰기 전용 DB 역할
──────────────────────────────────────       ──────────────────────────────────────
노트북 생성기                                  노트북 생성기
  │ HTTPS PUT /internal/reports/{t}/{slot}       │ DATABASE_URL=postgresql://gen_writer@localhost:15432/app
  │ Authorization: Bearer <기계 토큰>             │
  ▼                                             ▼
Caddy :443                                    로컬 포트 15432
  ▼                                             │  aws ssm start-session (포트 포워딩)
API: 토큰 해시 비교 → 본문 검증                   │  AWS 계정 IAM 자격 증명으로 인증
     (quality_status, data_as_of, 길이, 키)      ▼
  ▼                                           SSM 에이전트(EC2) → 컨테이너 5432
INSERT … ON CONFLICT (asset_id, slot)           ▼
  ▼                                           Postgres: gen_writer 역할은 ai_reports·assets에만 INSERT/UPDATE
Postgres
```

| 항목 | ⓐ ingest API | ⓑ SSM 포트 포워딩 |
|---|---|---|
| 동작 원리 | 생성기는 HTTP 클라이언트다. API가 계약(요청 스키마)을 검증하고 DB에 쓴다 | 생성기가 ORM으로 DB에 직접 쓴다. SSM이 노트북 포트와 EC2 안 5432를 터널로 잇는다. 5432를 인터넷에 열지 않는다 |
| 인증 | 기계 토큰 1개. 서버는 해시만 들고 원문은 SSM과 로컬 키체인에 둔다. 회전 가능 [출처: 결정서 2.8] | AWS IAM 자격 증명(세션 시작) + DB 역할 비밀번호 |
| 스키마 결합 | 없다. 로컬 코드와 배포 스키마가 어긋나도 API 계약이 막는다 | 있다. 로컬 ORM 모델이 배포 스키마와 맞아야 한다(C-05) [출처: 결정서 2.8] |
| 멱등 | `PUT` + `(asset_id, slot)` 유일 제약. 같은 요청을 두 번 보내도 1건 | 생성기가 같은 `ON CONFLICT`를 써야 한다. 유일 제약은 같이 필요 |
| 직전 리포트 읽기 | `GET /internal/reports/{ticker}/latest` | 직접 SELECT |
| 새 코드 | 엔드포인트 2개, 토큰 검증, 요청 스키마 | 거의 없음. 터널 스크립트와 DB 역할 |
| 노트북에 남는 비밀 | 기계 토큰(쓰기 범위가 리포트로 한정) | DB 쓰기 자격 증명 + AWS 자격 증명 |
| B로 갈 때 | ingest 엔드포인트도 Java로 옮긴다 | 바뀌지 않는다. 다만 Flyway 스키마와 Python ORM을 맞춰야 한다 |
| 점수 [판단] | 30 | 24 |
| 결정서 권장 | **권장** | 두 번째 안 |

- 근거: 결정서 2.8. 점수는 판단이다.
- 두 안 모두 `ai_reports`에 `(asset_id, slot)` 유일 제약이 필요하다. 지금은 유일 제약이 없다(R-06). `slot`의 정의도 아직 없다. 8절 열린 결정 2를 본다.
- 코드 단계(PR-0~PR-12)에서는 이 결정이 필요 없다. 생성기는 로컬 Postgres에 바로 쓴다. 인프라 단계 진입 전에 정하면 된다.

---

## 4. 파이프라인 상세

각 파이프라인을 같은 틀로 적는다: 지금 → 목표 단계 → 데이터 모양 → 실패 처리 → 멱등 → 관측 → 테스트 → 해결하는 ID.

### 4(a). 시장 데이터 파이프라인

#### 지금

```
APScheduler (웹 프로세스)
  update_prices_task (5분) ─> _collect_prices_group ─> 자산마다 fetch_asset_data
        │                                              ├─ live 티커: price_providers (Finnhub, FMP, CoinGecko, data.go.kr, open.er-api)
        │                                              │             macro_service (FRED, ECOS)
        │                                              └─ 그 밖: demo_market_data (결정적 mock)
        └─> _coerce_normalized_payload (provider_meta 버림) ─> market_cache["prices"]
  update_news_task (60분) ─> market_cache["news"]
요청 GET /api/market/latest-context/{t} ─> TTL 10분 캐시 → 없으면 공급자 8초 제한 호출
```

- 근거: 가이드 2.1·5.2. live 기본 티커는 9개(`DGS10,XAU,BTC-USD,NVDA,005930.KS,^GSPC,^IXIC,KRW=X,^KS11`)다.
- 문제: 0 고착(M-02, M-05, M-07), 실패 결과 장기 캐시(M-07), KRW=X 등락 항상 0(M-11), mock 표시 없음(F-01, M-04), 실패를 `fresh`로 표시(점검 NEW), 메모리 캐시(M-15), FRED 5분마다 호출(M-06), 같은 provider 사본 두 벌(M-08).

#### 목표 단계

| # | 단계 | 누가 | 들어가는 PR |
|---|---|---|---|
| 1 | 공급자 호출 | 워커 | PR-12에서 워커로 이동 |
| 2 | 값 판정: `currentPrice`가 0이거나 비면 직전 값 유지 | 워커 | PR-1 (판정 위치를 `_collect_prices_group` 한 곳으로) |
| 3 | 저장: `market_quotes`·`market_news` upsert | 워커 | PR-12 |
| 4 | 읽기: API가 테이블을 읽고, live 밖 티커는 `demo_market_data`로 채우며 `source="demo_mock"`을 붙인다 | API | PR-5a(필드), PR-12(테이블) (**2026-12-22 개정:** 가짜 값(`demo_mock`)으로 채우지 않는다. 값이 없으면 "자료 없음"이다. 근거: 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절.) |
| 5 | 표시: `demo_mock`이면 "예시 데이터" 배지, `as_of`는 "기준 시각" | 프론트 | PR-5a (**2026-12-22 개정:** 가짜 값(`demo_mock`)으로 채우지 않는다. 값이 없으면 "자료 없음"이다. 근거: 단계 1 설계서 3.4의 셋째 방향, 수집 설계 12절.) |

- 캐시 규칙 "0·빈 결과는 저장하지 않고 쿨다운만"은 스냅숏·history 캐시에만 둔다. `_cache_set` 공통 규칙으로 두지 않는다. market_cap처럼 정상값이 0일 수 있는 캐시가 오작동하기 때문이다 [출처: 해결 계획 PR-1].
- 공급자별 갱신 주기 표(`data_sources`)는 계획상 B 항목이다 [출처: 해결 계획 5절]. M-06(FRED 과호출)은 이 표로 푼다.

#### 데이터 모양

응답 `GET /api/market/prices` (PR-5a 뒤):

```json
{
  "<group>": [
    { "symbol": "NVDA", "currentPrice": 0.0, "changePercent": 0.0,
      "source": "finnhub | fmp | ... | demo_mock", "as_of": "ISO-8601" }
  ]
}
```

- 그룹 구조와 기존 필드는 그대로 두고 `source`, `as_of`만 더한다 [출처: 해결 계획 PR-5a]. 위 값은 모양을 보이려는 예시다.
- KRW=X `changePercent`는 0 대신 `null`이다 [출처: 해결 계획 PR-1 M-11].
- latest-context의 `source_status`는 `fresh`/`stale`/`unavailable` enum이 된다. 실패하면 직전 성공 payload를 유지한다 [출처: 해결 계획 PR-5a].

테이블 [제안: 결정서 2.5가 이름만 정했다. 컬럼은 이 문서의 제안이다]:

| 테이블 | 컬럼 | 키 |
|---|---|---|
| `market_quotes` | `ticker`, `group_key`, `payload_json`(지금 응답 항목 그대로, `history_prices` 포함), `source`, `as_of`, `fetched_at`, `last_error_code`, `last_error_at` | PK `ticker` |
| `market_news` | `id`, `scope`(그룹 또는 티커), `title`, `url`, `source`, `published_at`, `fingerprint`, `fetched_at` | unique(`scope`, `fingerprint`) |

- `payload_json`에 지금 응답 모양을 그대로 넣는 이유: 프론트 계약을 바꾸지 않고 저장 위치만 옮긴다. 컬럼을 잘게 나누는 일은 필요가 생길 때 한다(Laziness).
- demo 값은 저장하지 않는다. 결정적 함수라 읽을 때 만들면 된다.

#### 실패 처리

- 공급자 실패: 행을 덮어쓰지 않는다. `last_error_code`와 `last_error_at`만 쓴다 [제안]. API는 `as_of`가 오래된 값을 그대로 주고, 화면은 기준 시각으로 낡음을 보인다.
- 오류 문자열은 코드값(`provider_timeout` 등)으로만 남긴다. 원문 예외는 응답에 싣지 않는다 [출처: 분석 M-10·F-05·C-07, P0에서 처리].

#### 멱등

- upsert 키가 `ticker`라 같은 잡이 두 번 돌아도 행은 하나다. 같은 입력이면 같은 상태로 수렴한다.

#### 관측

- 로그 필드 [제안]: `job=update_prices`, `ticker`, `provider`, `outcome`(`ok`/`kept_previous`/`failed`), `latency_ms`.
- 지표: 시세 신선도 = `now - max(as_of)` [출처: 결정서 2.12 운영 신호 3개 중 하나]. FMP 하루 호출 수 대비 `FMP_DAILY_CALL_BUDGET`(180) [제안].

#### 테스트

| 종류 | 내용 | 근거 |
|---|---|---|
| 단위 | 공급자가 0을 돌려주는 가짜로 `update_prices_task`를 두 번 → 직전 값 유지, FMP 스냅숏 캐시에 0 항목 없음 | 해결 계획 PR-1 |
| 계약 | 응답에 `source`·`as_of`가 있고 enum 밖 값이 없다 | 해결 계획 PR-5a |
| 통합 (`-m postgres`) | 워커가 쓰고 API를 재시작해도 `/api/market/prices`가 비지 않는다 | 결정서 5절 Phase 2 검증 |
| E2E | live 밖 티커 상세에 "예시 데이터" 배지, live 티커에는 없음 | 해결 계획 PR-5a |

#### 해결하는 ID

PR-0: M-12, M-13, M-16 · PR-1: M-02, M-05, M-07, M-11, C-17(정규화) · PR-4: M-08 · PR-5a: F-01, M-04, M-10(enum), F-12 · PR-8: M-09 · PR-12: M-15, C-08 · B 목록: M-03(완전판), M-06, M-14 [출처: 해결 계획 9절].

---

### 4(b). AI 리포트 파이프라인

#### 전체 흐름 (목표)

```mermaid
flowchart LR
  CLI[로컬 CLI<br/>generate_reports --tickers] --> FETCH[yfinance 수집<br/>REPORT_DATA_PROVIDER=yfinance]
  FETCH --> FACTS[결정적 report_facts<br/>+ readiness 등급]
  FACTS -->|blocked| STOP[저장 안 함, 실행 기록에 사유]
  FACTS -->|ready / limited| GRAPH[LangGraph]
  GRAPH --> GATES[게이트 3개 + 편집장]
  GATES -->|통과| PASS[quality_status=pass]
  GATES -->|루프 소진 후 정제 통과| SAN[quality_status=sanitized_unreviewed]
  GATES -->|정제도 실패| FAIL[저장 안 함]
  PASS --> STORE[(ai_reports<br/>unique asset_id, slot)]
  SAN --> STORE
  STORE --> API[GET /api/reports/ticker<br/>metadata 2개 키]
  API --> UI[ReportCard 배지·기준 시각·출처]
```

#### ① 수집: 로컬 yfinance → 결정적 `report_facts`

(**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).)

| | 지금 | 목표 |
|---|---|---|
| 실행 | 웹 프로세스 스케줄러, 기동 60초 뒤 + 6시간마다 [출처: 가이드 5.3] | 노트북에서 `python -m app.jobs.generate_reports --tickers NVDA,^GSPC` [출처: 해결 계획 4-1]. 스케줄러와 같은 함수를 쓴다 |
| 대상 | `REPORT_SCHEDULER_TARGET_TICKERS` = `DGS10,XAU,BTC-USD,NVDA,005930.KS` | `--tickers` 인자. 기본값은 같은 설정 [제안] |
| 입력 데이터 | `market_cache` 시세 + latest-context + `external_api_service.py`(provider 사본, M-08) | provider 인터페이스 뒤의 수집기. `REPORT_DATA_PROVIDER=yfinance|live`로 고른다. 로컬 기본은 `yfinance` [출처: 해결 계획 4-1 PR-4 단계 0] |
| 숫자 근거 | 비미국 자산은 구조화 값이 비어 거시 숫자가 미지원 | 가격, 기간 수익률, 재무 요약, 거시값(금리, 환율)을 yfinance에서 결정적으로 채운다 |
| 저장 | — | 해석·요약과 출처 표기만. 원시 시계열은 저장·노출하지 않는다 |

- 지금 코드에는 `yfinance` 의존성이 없다. `backend/app/jobs/` 패키지도 없다 [코드: `requirements.txt`, `backend/app/` 목록]. 둘 다 PR-4에서 새로 생긴다.
- 내부 티커와 Yahoo 심볼의 대응표(예: `XAU`→`GC=F`, `DGS10`→`^TNX`)가 필요하다 [제안]. `DGS10`(FRED)과 `^TNX`가 같은 값인지는 확인하지 않았다 [미확인]. 다르면 리포트 본문에 어느 쪽 값인지 적는다.
- readiness 등급은 `ready`/`limited`/`blocked` 셋이다 [코드: `ai_service.py:474-478`]. `blocked`이면 LLM을 부르지 않는다 [출처: 가이드 2.2].
- 점검에서 mock 자산(AAPL)이 `limited`로 통과했다 [출처: 점검 2절]. 목표에서는 `source="demo_mock"`인 값은 `report_facts`에 넣지 않는다 [제안]. 그러면 mock 자산은 `blocked`가 된다.

#### ② LangGraph 노드

```
START ─┬─ financial_agent ─┐
       ├─ news_agent ──────┼─ synthesizer_node ─┬─ bull_agent_node ──┐
       └─ macro_agent ─────┘                    ├─ bear_agent_node ──┼─ research_packet_node ─ writer_node
                                                └─ risk_officer_node ┘
writer_node ─ report_format_validator_node ─(route_format_check)─ fact_checker_node
            ─(route_fact_check)─ qualitative_claim_checker_node
            ─(route_qualitative_check)─ evaluator_node ─(route_evaluation)─ END
                                       └─ evaluator_bypass_node ─ END   (ENABLE_REPORT_EVALUATOR=false)
게이트 실패 → writer_node로 돌아감. revision_count >= REPORT_MAX_REVISIONS(7)이면 END.
```

- 근거: 가이드 2.2 4단계.
- LLM을 부르는 노드: `financial_agent`, `news_agent`, `macro_agent`(ReAct, 도구 `search_tool`·`calculator_tool`), `synthesizer_node`(구조화 출력 `StructuredFacts`), `writer_node`, `evaluator_node`(구조화 출력 `EvaluationResult`).
- 부르지 않는 노드: bull/bear/risk, `research_packet_node`, 게이트 3개, `evaluator_bypass_node`.
- 노드 그래프 모양은 바꾸지 않는다. 바뀌는 것은 노드가 받는 **근거 집합**과 게이트의 **판정 기준**이다.
- 지금 노드는 동기 함수이고 `_run_async`로 비동기 호출을 감싼다(R-13). 노드를 `async def`로 바꾸는 것은 계획상 B 항목(R-10)이다 [출처: 해결 계획 5절]. 로컬 생성기는 요청을 받지 않으므로 이벤트 루프 블로킹의 피해가 서버보다 작다 [추정].

#### ③ 게이트

| 게이트 | 무엇을 보나 | 지금의 구멍 | 목표 (PR-4) |
|---|---|---|---|
| 형식 `report_format_validator_node` | 섹션 구조, 토픽 문단 | "실질 논의" 기준이 약하다: 12자 이상 + 근거 단어 하나 (R-18) | 기준은 그대로, 의도를 docstring에 적는다 |
| 숫자 `fact_checker_node` | 본문 숫자가 허용 집합에 있나 | 허용 집합에 LLM 출력 `structured_facts`가 있다 (R-03). 직전 리포트 숫자는 집합에 없는데 Delta를 쓰라고 한다 (R-15) | 허용 집합 = 결정적 `report_facts`만. writer·fact_checker 프롬프트의 "structured_facts의 숫자를 쓰라" 지시도 같은 PR에서 고친다 |
| 정성 `qualitative_claim_checker_node` | 정성 주장에 근거가 있나 | risk 노드의 "누락된 필수 팩트: <키>" 문구, `bull_thesis`·`bear_thesis`·`risk_review`가 근거가 된다 (R-02) | 그 문구와 LLM 출력을 근거에서 뺀다 |
| 편집장 `evaluator_node` | LLM 평가 | 통과해도 `revision_count`+1 (R-07). 피드백을 덮어써 결정적 게이트 피드백이 사라짐 (R-14) | `revision_count`는 실패 회차만. 피드백은 최근 실패 1회분만 |

**폴백과 `quality_status`.**

| 값 | 지금 | 목표 |
|---|---|---|
| `pass` | 게이트 통과 또는 폴백 정제 통과 모두 [코드: `ai_service.py:689`] | 게이트와 편집장을 모두 통과한 것만 |
| `sanitized_unreviewed` | 없음 | 루프 소진 뒤 근거 없는 숫자를 `(수치 미확인)`으로 바꾸고 결정적 게이트를 재검사해 통과한 것. 편집장을 거치지 않았다는 뜻. `_build_generation_metadata`가 `pass`로 덮으므로 그 **뒤에** 설정한다 [출처: 해결 계획 PR-4 단계 5] |
| `blocked` | metadata에만 생기고 예외로 끝난다. 저장 안 됨 [출처: 점검 2절] | 같다. 저장하지 않는다 |
| `failed` | 같다 | 같다 |
| `scheduled_pending` | 프론트 전용 가짜 값 (`AssetDetail.jsx:129`) | 없앤다. 404를 enum 분기로 처리 [출처: 해결 계획 PR-5a] |

- 판정을 바꾸는 이유: 지금 `pass`가 "검증됨"을 뜻하지 않는다. 사용자에게 보이는 표시가 사실과 다르다(R-01).
- 포기한 것: 게이트를 엄격하게 하면 재시도가 늘어 LLM 비용이 늘 수 있다 [출처: 해결 계획 6절 승인 #1]. 그래서 PR-4는 단계마다 자산군별 통과/차단 표를 남기고 사용자가 보고 병합한다.
- 한계: 비교 표는 저장에 성공한 리포트만으로 만든다. 실패는 기록되지 않았기 때문이다(R-11). 생존 편향이 있다 [출처: 해결 계획 PR-4 단계 1].

#### ④ 저장과 멱등

`ai_reports` 지금 컬럼: `asset_id`, `bull_summary`, `bear_summary`, `final_content`, `quality_status`, `quality_feedback`, `format_check_pass`, `fact_check_pass`, `qualitative_check_pass`, `revision_count`, `data_as_of`, `source_summary`, `risk_summary`, `analysis_framework`, `metadata_json`, `created_at` [출처: 가이드 4절].

| 항목 | 지금 | 목표 |
|---|---|---|
| 중복 방지 | 6시간 쿨다운. 기준이 로컬 `datetime.now()`라 KST에서 실행하면 걸리지 않는다 (R-05) | `slot` 컬럼 + unique(`asset_id`, `slot`) [출처: 결정서 2.8]. 쿨다운 계산은 `utcnow()` [출처: 해결 계획 PR-4 단계 7] |
| 재실행 | 새 행이 생긴다 | 같은 `(asset_id, slot)`이면 덮어쓴다(마지막 실행이 이긴다) [제안: `PUT` 의미와 맞춤] |
| `data_as_of` | LLM 출력 `structured_facts.data_as_of`를 먼저 씀 (R-08) | `report_facts.price.as_of`만 |
| `revision_count` | writer 호출 수 (R-07) | 실패 회차만 |
| 실패 기록 | 없음 (R-11) | 로컬 실행 기록에 남긴다 [제안, 8절 열린 결정 3] |
| 세션 | 한 세션이 모든 티커 동안 열려 있다 (R-10) | 티커마다 짧은 세션 [출처: 해결 계획 5절]. ingest API를 쓰면 생성기는 DB 세션이 없다 |

- `slot`의 뜻은 아직 정하지 않았다. 8절 열린 결정 2.

#### ⑤ API가 노출하는 것

`GET /api/reports/{ticker}` (권한: `require_report_access`, PLUS·PRO):

```json
{
  "ticker": "NVDA",
  "bull_summary": "...", "bear_summary": "...", "final_content": "...",
  "created_at": "ISO-8601",
  "metadata": { "quality_status": "pass | sanitized_unreviewed", "data_as_of": "ISO-8601" }
}
```

- `metadata`는 지금 항상 `{}`다. provider 예외·URL 유출을 막으려는 의도적 결정이었다. 그래서 **화이트리스트 2개만** 연다 [출처: 해결 계획 PR-5a, 승인 #9].
- 티커는 대문자로 정규화한다. 지금은 `nvda`가 404다 (C-17) [출처: 해결 계획 PR-1].
- `POST /api/ai/generate/{ticker}`(항상 403)는 지운다 (C-11) [출처: 해결 계획 PR-8].
- 리포트 출처 문구("데이터: Yahoo Finance via yfinance")는 본문(`source_summary`) 안에 싣는다 [제안]. `metadata` 화이트리스트를 늘리지 않기 위해서다.

#### ⑥ 화면

| 상태 | 지금 | 목표 |
|---|---|---|
| 리포트 없음(404) | "The scheduled AI report is not ready yet." 영어 문구 [출처: 점검 2절] | enum 분기. 한국어 문구 [제안] |
| `pass` | 표시 | 기준 시각(`data_as_of`)과 함께 표시 |
| `sanitized_unreviewed` | 구분 없음 | "자동 검증만 통과" 배지. 챗봇 리포트 답변과 digest에도 같은 문구 한 줄 [출처: 해결 계획 PR-5b] |
| 권한 없음(403) | Paywall | 같다 |
| 자산 이동 A→B→A | B의 상태가 보인다 (F-02) | 상세 라우트에 `key={ticker}`. 리포트·댓글·편집 상태가 함께 초기화 [출처: 해결 계획 PR-6] |

#### ⑦ 비용 통제

| 장치 | 값 | 근거 |
|---|---|---|
| LLM 전 차단 | readiness `blocked`면 LLM 0회 | 가이드 2.2 |
| 모델 | `gpt-4o-mini` (하드코딩) | [코드: `services/graph/llm.py:8`], R-19 |
| 재작성 상한 | `REPORT_MAX_REVISIONS=7` | 가이드 5.3 |
| 1회 실행 상한 | `REPORT_SCHEDULER_MAX_REPORTS_PER_RUN=5` | 가이드 5.3 |
| 프롬프트 길이 | 피드백은 최근 실패 1회분만(R-14). 직전 리포트는 결정적 팩트만(R-15) | 해결 계획 PR-4 단계 6·7 |
| 쓸모없는 상태 | `MemorySaver` 제거(R-09) | 해결 계획 PR-0 |
| 사용자 유발 | 없음. 사용자 요청은 리포트를 만들지 않는다 | 가이드 7.4 |
| 측정 | 실행마다 토큰 수와 소요 시간을 기록 [제안] | — |

- 리포트 1건의 토큰·비용은 재지 않았다. PR-4에서 기록을 시작한 뒤 숫자를 말한다.

#### 관측

- 실행 기록 필드 [제안]: `ticker`, `slot`, `readiness`, `revision_count`, 게이트별 실패 횟수, `quality_status` 또는 실패 사유, `prompt_tokens`, `completion_tokens`, `duration_ms`.
- 자산군별 `pass`/`sanitized_unreviewed`/차단 비율. `backend/scripts/gate_replay.py`가 같은 표를 만든다 [출처: 해결 계획 PR-4 단계 1].

#### 테스트

| 종류 | 내용 | 근거 |
|---|---|---|
| 단위 | `structured_facts`에만 있는 숫자 → 실패. "누락된 필수 팩트: regulatory_or_etf_news"만으로 통과하던 사례 → 실패. 폴백 저장본 → `sanitized_unreviewed` | 해결 계획 PR-4 |
| 회귀 | `gate_replay.py`로 자산군별 표 4벌 비교 | 해결 계획 PR-4 |
| 단위 | yfinance 수집기를 기록된 응답으로 돌린다. 네트워크 없이 `report_facts`가 결정적으로 나온다 [제안] | — |
| 계약 | `metadata` 키가 정확히 두 개, enum 밖 값 없음 | 해결 계획 PR-5a |
| 통합 | 같은 `(asset_id, slot)`을 두 번 저장해도 1건 | 결정서 5절 Phase 2 검증 |
| E2E | `sanitized_unreviewed` 리포트 1건 시드 → 화면, 챗봇 답변, digest 세 곳에 문구 | 해결 계획 PR-5b |
| 실행 안 함 | 실제 OpenAI 호출 | 해결 계획 7절 |

#### 해결하는 ID

PR-0: R-09, R-16, R-17 · PR-4: M-08, R-01, R-02, R-03, R-05, R-07, R-08, R-12, R-14, R-15, R-18, R-20 · PR-5a: F-12 · PR-5b: R-01(표시) · PR-6: F-02 · PR-7: R-13(분기) · PR-8: C-11 · B 목록: R-06, R-10, R-11, R-19 [출처: 해결 계획 9절].

---

### 4(c). 알림 파이프라인

#### 지금

| 이벤트 | 만드는 곳 | 상태 |
|---|---|---|
| 정시 다이제스트 | cron 잡 → `create_scheduled_digest_notifications` | 동작. `ENABLE_NOTIFICATION_SCHEDULER` 기본 `False` [출처: 가이드 5.6]. `daily_digest_enabled`를 보지 않는다 (N-08) |
| 가격 변동 | `evaluate_notifications` → `_evaluate_price_change` | 코드는 있고 스케줄에 없다 (N-07) |
| 뉴스 | `_evaluate_news` | 같다 |
| 새 리포트 | `_evaluate_report` | 같다 |
| 채널 연결 환영 | `verify_telegram`, `confirm_email` | 동작 |
| 가입 환영 | `login_with_google` 요청 안에서 Gmail 동기 발송 | 동작. 이벤트 루프를 막는다 (C-02) |
| 테스트 | `POST /api/notifications/test` | 다른 사용자의 pending까지 보낸다 (N-05) |

#### 목표 단계

```mermaid
flowchart LR
  subgraph EVENTS[생성]
    D[다이제스트 cron] --> R
    P[가격·뉴스 평가 10분] --> R
    W[가입 환영: API가 이벤트만 INSERT] --> R
  end
  R[규칙 적용<br/>토글·권한·쿨다운·dedupe] --> OB[(notification_events<br/>pending / in_app은 sent)]
  OB --> CL[워커: SKIP LOCKED로 1건 집기<br/>임대 2분, attempts+1]
  CL --> QH{조용한 시간?}
  QH -->|예| DEF[next_attempt_at=조용한 시간 끝, attempts 되돌림]
  QH -->|아니오| EN{발송 직전 권한 재확인<br/>welcome은 제외}
  EN --> TG[Telegram httpx]
  EN --> EM[Gmail httpx, 토큰 캐시]
  TG --> RES[sent / 재시도 / failed]
  EM --> RES
  OB --> INBOX[앱 내 알림함<br/>GET 목록, 읽음 처리]
```

**① 이벤트 생성 규칙.**

| 이벤트 | 조건 | dedupe_key | 채널 | PR |
|---|---|---|---|---|
| digest | 즐겨찾기가 있고 `daily_digest_enabled`가 참 | `digest:{user_id}:{날짜}:{HHMM}` [코드: `notification_service.py:779`] | telegram, email (in_app 포함 여부는 8절 열린 결정 6) | PR-2 (N-08) |
| price_change | `price_change_enabled`, `abs(changePercent) >= 임계값`(사용자 값 또는 기본 3%), 쿨다운 180분 | `price:{ticker}:{YYYYMMDD}:{bucket}` [코드: `:855`] | `_active_channels` 결과 | PR-9 |
| news | `news_enabled`, 직전 지문에 없는 새 뉴스, 쿨다운 180분 | `news:{ticker}:{fingerprint}` [코드: `:908`] | 같다 | PR-9 |
| report | `report_enabled`, 새 리포트 id | `report:{ticker}:{report_id}` [코드: `:968`] | 같다 | 범위 미정 (8절 열린 결정 7) |
| welcome (가입) | 신규 가입. 수신 주소를 `payload_json.destination`에 싣는다 | `welcome:{user_id}:{channel}` [코드: `:672`] | email | PR-7 (C-02) |
| test | 요청한 사용자 것만 보낸다 | `test:{user_id}:{ticker}:{epoch}` [코드: `:655`] | 연결된 채널 | PR-2 (N-05) |

- 임계값·쿨다운 기본값: `NOTIFICATION_DEFAULT_PRICE_THRESHOLD_PERCENT=3`, `NOTIFICATION_DEFAULT_COOLDOWN_MINUTES=180`, 평가 주기 `NOTIFICATION_EVALUATION_INTERVAL_MINUTES=10`(지금은 읽는 곳 없음) [출처: 가이드 5.6].
- **PR-9에서 고칠 것 (이 문서가 찾은 것, 코드 읽기만 했고 실행하지 않았다).** `evaluate_notifications`는 즐겨찾기 행마다 돈다. 그런데 `asset_notification_snapshots`는 티커 하나에 행 하나다 [코드: `notification_service.py:786-810`]. 사용자 A를 평가할 때 `_evaluate_news`가 `snapshot.last_news_fingerprints`를 새 지문으로 바꾼다 [코드: `:872-874`]. 같은 티커를 즐겨찾기한 사용자 B를 평가할 때는 이미 바뀐 지문과 비교하므로 새 뉴스가 없다고 판단한다 [추정: 실행 확인 전]. 고치는 방향 [제안]: 티커마다 "새 뉴스 목록"을 한 번 계산하고 지문을 갱신한 뒤, 그 결과를 그 티커의 모든 사용자에게 뿌린다. 테스트는 "같은 티커를 즐겨찾기한 두 사용자가 모두 뉴스 알림을 받는다"이다.
- 가격 평가는 `market_cache`의 `changePercent`를 읽는다. 공급자 0 고착(M-02)이 있으면 판정이 틀린다. 그래서 PR-1이 PR-9보다 먼저다.

**② 발송 (outbox).**

| 단계 | 지금 | 목표 (PR-7) |
|---|---|---|
| 집기 | `pending`을 최대 50건 SELECT. 잠금 없음 (N-04) | `SELECT … FOR UPDATE SKIP LOCKED LIMIT 1` |
| 임대 | 없음 | `status='sending'`, `next_attempt_at=now+2분`, `attempts+=1` 후 **커밋** |
| 발송 | 동기 `urlopen` 8초 (N-03) | `httpx.AsyncClient`. Gmail access token은 만료 전까지 캐시 |
| 결과 | 배치 끝에 한 번 커밋 | 건마다 커밋 |
| 실패 | `attempts`+1, `next_attempt_at=now+2^attempts분`, 3회면 `failed` [코드: `:1012-1024`] | 같은 백오프. 상한은 8절 열린 결정 5 |
| 임대 만료 | — | 2분이 지난 `sending`은 다시 집는다. 상한이면 `failed` |
| 권한 | 발송 시점에 다시 보지 않음 (N-10) | 다시 본다. 단 `welcome`은 제외. FREE 사용자도 환영 메일은 받아야 한다 |
| 호출자 | 다이제스트 잡, 1분 잡, `/test` 셋이 같은 함수 | 워커의 발송 잡 하나 (PR-12). `/test`는 이벤트만 만든다 [제안] |

- 임대 2분은 건당 최악 16초(토큰 갱신 8초 + 발송 8초)보다 충분히 길게 잡은 값이다 [출처: 해결 계획 PR-7].

**③ 채널.**

| 채널 | 등급 | 지금 | 목표 |
|---|---|---|---|
| in_app | 모든 등급 (`MyPage.jsx:400` 문구) | 생성 즉시 `sent`. 보여 줄 화면 없음 | 알림함에서 보인다 (PR-10) |
| telegram | PLUS 이상 + 인증된 연결 + `telegram_enabled` | 동기 발송 | httpx |
| email | PLUS 이상 + 인증된 연결 + `email_enabled`. welcome은 예외 | 동기 발송 | httpx + 토큰 캐시 |

**④ 앱 내 알림함 (PR-10).** 지금 있는 것은 `GET /api/notifications/history`(limit 1~100, 라우트된 화면이 부르지 않음)다 [코드: `api/notifications.py:237-241`, 출처: API 10.10]. 목표 [제안]:

| 항목 | 내용 |
|---|---|
| 스키마 | `notification_events.read_at` (nullable). Alembic 마이그레이션 |
| 목록 | `GET /api/notifications/inbox?before_id=&limit=20` → `{items:[{id, event_type, ticker, title, body, created_at, read_at}], unread_count}`. `channel='in_app'`만 |
| 읽음 | `POST /api/notifications/inbox/{id}/read`, `POST /api/notifications/inbox/read-all`. 둘 다 멱등 |
| 화면 | 헤더 종 아이콘 + 안 읽은 수 + 목록 패널. 항목을 누르면 자산 상세로 |
| 갱신 | 화면 포커스·이동 때 다시 읽는다. 실시간 푸시(SSE·WebSocket)는 하지 않는다 [제안] |

- 기존 `/history`를 넓힐지 새 경로를 만들지는 8절 열린 결정 8.
- 결정서 7절 질문 9는 `/api/notifications/history`를 지우자고 권했다. 알림함을 만들기로 하면서 그 권장과 충돌한다(10절 불일치 7).

**⑤ 선호도 토글이 실제로 막게 하기.**

| 토글 | 지금 | 목표 | PR |
|---|---|---|---|
| `telegram_enabled`, `email_enabled` | 동작 | 그대로 | — |
| `daily_digest_enabled` | 무시 | digest 생성 조건 | PR-2 |
| `quiet_hours_start/end`, `timezone` | 저장만, 검증 없음(`"99:99"`, `"Mars/Base"` 저장됨) | 형식 검증(`HH:MM`, IANA 이름). 발송 시점에 사용자 시간대로 판정 | PR-2 [출처: 해결 계획 4-3 표] |
| `price_change_enabled`, 임계값, `news_enabled` | 평가 잡이 없음 | 평가 잡 연결 | PR-9 |
| 화면 컨트롤 | MyPage에는 Telegram/Email 두 개만 | 나머지 토글과 조용한 시간을 MyPage에 | PR-9 또는 PR-10 [제안] |

- 조용한 시간을 어디서 판정하나 [제안]:
  - 선택지 ①: 이벤트를 만들 때 막는다. ②: 발송할 때 미룬다.
  - ②를 고른다. 조용한 시간이 끝나면 쌓인 알림이 나가야 하기 때문이다. ①은 알림을 버린다.
  - 미룰 때는 `next_attempt_at`을 조용한 시간 끝으로 옮기고 `attempts`를 올리지 않는다. 실패가 아니기 때문이다.
  - in_app은 조용한 시간과 무관하게 바로 보인다. 소리가 나지 않는 채널이다.

#### 데이터 모양

`notification_events` [코드: `models.py:318-342`]: `id`, `user_id`, `ticker`, `event_type`, `severity`, `title`, `body`, `payload_json`, `dedupe_key`, `status`, `channel`, `error_message`, `attempts`, `next_attempt_at`, `created_at`, `sent_at`. unique(`user_id`, `dedupe_key`, `channel`). 목표에서 `status`에 `sending`이 더해지고 [출처: 해결 계획 PR-7], `read_at`이 더해진다 [제안].

#### 실패 처리

- 채널 연결이 없으면 바로 `failed` (지금과 같다).
- 권한이 사라졌으면 `failed` + `error_message="entitlement_revoked"` [제안].
- 외부 4xx(잘못된 chat_id 등)는 재시도해도 같으므로 바로 `failed`, 5xx·타임아웃은 백오프 재시도 [제안].

#### 멱등

- 생성: unique(`user_id`, `dedupe_key`, `channel`) + `INSERT … ON CONFLICT DO NOTHING` (N-09) [출처: 해결 계획 PR-7]. 지금은 조회 후 insert라 경합 시 `IntegrityError`가 나고 남은 사용자가 모두 빠진다.
- 발송: 최소 한 번. 정확히 한 번은 보장하지 않는다. 외부 채널(Telegram, Gmail)에 멱등 키를 줄 수단이 없기 때문이다 [추정].

#### 관측

- 지표: 발송 적체(`pending` 수, 가장 오래된 행의 나이), 워커 하트비트 [출처: 결정서 2.12].
- 로그 필드 [제안]: `event_id`, `event_type`, `channel`, `attempt`, `outcome`, `latency_ms`, `error_code`. 본문과 수신 주소는 남기지 않는다.

#### 테스트

| 종류 | 내용 | 근거 |
|---|---|---|
| 단위 | FREE 사용자 환영 이벤트 발송, `/test`가 다른 사용자 이벤트를 보내지 않음, digest 끔 → 이벤트 0건 | 해결 계획 PR-2 |
| 단위 | FREE 사용자 가입 → welcome 이벤트 → 발송기가 계정 주소로 보냄 | 해결 계획 PR-7 |
| 통합 (`-m postgres`) | 발송 태스크 2개 동시, 이벤트 20건 각각 정확히 1회. 임대 지난 `sending` 재집기 시 attempts 증가 | 해결 계획 PR-7 |
| 성능 | Gmail 응답을 8초 늦춘 가짜 서버로 `/test` 호출 중 `/health` p95. 수정 후 100ms 초과면 실패. 기준선은 지금 코드에서 먼저 잰다 | 해결 계획 PR-7 |
| 단위 [제안] | 같은 티커 두 사용자 모두 뉴스 알림, 임계값 미만 무알림, 쿨다운 안 무알림, 조용한 시간 → 미뤄진 뒤 발송 | PR-9 |
| E2E [제안] | 알림함에 안 읽은 수 표시 → 읽음 → 0 | PR-10 |

#### 해결하는 ID

PR-2: N-05, N-08, N-10, N-11, C-15 · PR-7: N-03, N-04(최소), N-09, N-12, C-02 · PR-9: N-07 취소분(연결) · PR-10: 점검 NEW(앱 내 알림 화면) · PR-12/B: N-04(완전판) [출처: 해결 계획 9절, 4-3].

---

### 4(d). 챗봇 파이프라인

#### 단계

| # | 단계 | 지금 | 목표 | PR |
|---|---|---|---|---|
| 1 | 권한 | `require_chatbot_access` (PRO) | 같다 | — |
| 2 | 입력 검증 | `role`이 자유 문자열 ≤20자 (H-09). `context.ticker`를 그대로 믿음 (H-08) | `role: Literal["user","assistant"]`. `context.ticker`는 알려진 목록에 있을 때만 | PR-3 |
| 3 | 비금융 필터 | 규칙 경로에만 있다. LLM 경로는 모든 질문을 LLM에 보냄 (H-13) | LLM 경로 **앞에** 규칙 필터 | PR-3 |
| 4 | 의도 판정 | 부분 문자열 + dict 순서. "오늘 시장 요약"이 리포트 도움말로 (H-06) | 우선순위가 적힌 규칙 표 + 단어 경계 매칭 (Model the Domain) | PR-3 |
| 5 | 엔티티 | 1글자 별칭 "금", "은"이 부분 매칭. "댓글은"의 "은"이 은(XAG) (H-07) | 1글자 별칭은 단독 토큰일 때만. 티커는 알려진 목록과 교차 확인 | PR-3 |
| 6 | 사이트 안내 의도 | "알림 설정", "구독 해지", "이 페이지 설명"을 비금융으로 거절. 즐겨찾기·로그인 안내가 현재 동작과 다름 [출처: 점검 9절 NEW] | 안내 의도 추가, 문구를 현재 동작에 맞춤 | PR-3 [출처: 해결 계획 4-3 표] |
| 7 | 일일 상한 | 없음 (H-04) | `chat_usage_daily`로 센다. 상한을 넘으면 LLM 없이 규칙 답 + 안내 | PR-3b |
| 8 | 그라운딩 | 저장된 리포트(`ai_reports JOIN assets`) + `market_cache` | 저장된 리포트 + `market_quotes` (PR-12) | PR-12 |
| 9 | LLM | `ENABLE_LLM_CHATBOT`(기본 false) + 키가 있을 때 `gpt-4o-mini` | 같다 | — |
| 10 | 수치 가드 | 원시 float와 비교. 프롬프트에는 `:+.2f` 반올림 값을 줌 (H-10) | 프롬프트에 준 것과 같은 포맷 문자열과 비교 | PR-3 |
| 11 | 품질 표시 | 없음 | `sanitized_unreviewed` 리포트를 인용하면 "자동 검증만 통과" 한 줄 | PR-5b |

#### 일일 상한의 데이터 모양 [출처: 해결 계획 4-2]

```sql
-- 테이블
chat_usage_daily(user_id, usage_date, llm_calls)   -- PK (user_id, usage_date) [제안]

-- LLM 호출 직전, 한 문장으로 세고 읽는다
INSERT INTO chat_usage_daily (user_id, usage_date, llm_calls) VALUES (:uid, :d, 1)
ON CONFLICT (user_id, usage_date) DO UPDATE SET llm_calls = chat_usage_daily.llm_calls + 1
RETURNING llm_calls;

-- 운영자가 사용량을 본다
SELECT usage_date, count(*), avg(llm_calls), max(llm_calls) FROM chat_usage_daily GROUP BY usage_date;
```

- 상한은 `CHATBOT_DAILY_LLM_LIMIT`(기본 30)이다 [결정]. 사용량을 보고 바꾼다.
- 메모리 카운터가 아니라 테이블인 이유: 재시작해도 남아야 "사용량을 보고 수정"할 수 있다 [출처: 해결 계획 4-2].
- `RETURNING` 값이 상한보다 크면 LLM을 부르지 않는다. 세기와 판정이 한 문장이라 동시 요청 둘이 둘 다 31번째를 통과하지 못한다 [제안].
- LLM 호출이 실패해도 센 것은 되돌리지 않는다 [제안]. 시도 횟수가 비용 노출의 상한이기 때문이다.
- `usage_date`의 시간대는 8절 열린 결정 10.

#### 요청·응답

- 요청 `ChatMessageRequest`: `message`(1~500자), `current_path`, `context{ticker, category}`, `history[]`(최대 24, `role`, `content`). `context.authenticated`, `conversation_id`, `client_message_id`는 PR-8에서 지운다 (H-14, F-17) [출처: API 8.1, 해결 계획 PR-8].
- 응답 `ChatResponse`: `answer`, `intent`, `confidence`, `actions[]`, `cards[]`, `requires_auth`, `safe_completion`, `disclaimer` [출처: API 8.1]. 상한 정보를 응답에 넣을지는 [제안] `llm_quota_remaining` 한 필드.

#### 실패 처리 (폴백 사다리)

1. LLM 꺼짐 또는 키 없음 → 규칙 답.
2. 상한 초과 → 규칙 답 + "오늘 AI 답변 한도(30회)를 모두 썼습니다" [출처: 해결 계획 4-2].
3. LLM 예외·타임아웃(`CHATBOT_LLM_TIMEOUT_SECONDS=20`) → 규칙 답. 지금도 예외면 `None`을 돌려 규칙 경로로 간다 [출처: API 8.1].
4. 수치 가드가 근거 없는 숫자를 찾음 → confidence를 낮추고 주의 문구.

#### 멱등

- 챗봇은 대화를 저장하지 않는다. 같은 메시지를 다시 보내면 다시 센다. `client_message_id`로 중복을 막는 안은 지금 계획에 없다 (필드를 지우기로 했다).

#### 관측

- 로그 필드 [제안]: `intent`, `entity`, `used_llm`, `llm_calls_today`, `prompt_tokens`, `completion_tokens`, `latency_ms`, `guard_flagged`. 메시지 본문은 남기지 않는다.
- 지표: LLM 호출 수, 상한 도달 사용자 수, 지연 [출처: 결정서 2.12 "토큰 수·지연·상한 도달"].

#### 테스트

- 대표 질문 표를 고정한다: "오늘 시장 요약" → `market_summary`, "지금 금융 뉴스" → XAU 아님, "삼성전자 리포트", "금 시세", "MS 주가" [출처: 해결 계획 PR-3]. 점검 9절의 18문항을 표에 더한다 [제안].
- 상한 초과 시 LLM을 부르지 않는다 [출처: 해결 계획 PR-3].
- [제안] Postgres에서 상한 직전 사용자로 동시 요청 2건 → LLM 호출 1건.
- 실기동: LLM 끈 상태로 대표 질문 5개를 보내 의도·엔티티가 표와 같다 [출처: 해결 계획 PR-3].

#### 해결하는 ID

PR-3: H-04(일일 상한), H-05, H-06, H-07, H-08, H-09, H-10, H-11, H-13 · PR-6: F-10 · PR-8: H-14, F-17 · B 목록: H-16 [출처: 해결 계획 9절].

---

### 4(e). 결제와 구독

#### 지금

```
mock:  Pricing → POST /api/billing/checkout → MockPaymentProvider → 결제 없이 ACTIVE 30일
toss:  Pricing → POST /api/billing/checkout → intent(billing_events에 pending으로 저장, B-07)
              → Toss 인증 페이지 → /billing/success → POST /api/billing/toss/billing-key → 항상 501 (B-06)
해지:  POST /api/billing/cancel → 로컬 상태만 CANCELED (B-10). 프론트 버튼 없음
웹훅:  POST /api/billing/webhook → mock은 HMAC-SHA256 검증, toss는 검증 없음 (B-05)
```

- 근거: API 9절, 가이드 7.6, 점검 8절.
- `PAYMENT_PROVIDER`가 비거나 오타면 503이다. mock으로 떨어지지 않는다 (B-01, P0에서 고침) [출처: 점검 8절].

#### 목표

| 항목 | A 코드 단계에서 | 그 뒤 (계획상 B 목록) |
|---|---|---|
| 웹훅 재처리 | `failed` 재전송은 조건부 갱신으로 집는다: `UPDATE billing_events SET processed_status='processing' WHERE id=:id AND processed_status='failed'`의 rowcount가 1일 때만 처리, `payload_hash`도 비교 (B-03) | — |
| 중복 판정 | `IntegrityError`면 `find_billing_event`로 다시 조회해 판정 (B-04) | — |
| 미검증 웹훅 | provider가 `toss`가 아니거나 서명 검증 수단이 없으면 본문을 저장하지 않고 로그만 (B-05) | Toss 웹훅 검증 방법은 Toss 문서로 확인 [미확인] |
| 리다이렉트 | `success_url`·`cancel_url`은 `FRONTEND_BASE_URL`과 origin이 같을 때만 (B-08) | — |
| 해지 UI | 마이페이지에 해지 버튼 (점검 8절) | provider 취소 API 호출 (B-10) |
| 이벤트 순서 | — | 현재 상태·발생 시각 비교 (B-02) |
| 정기결제 | — | billing-key 발급, 갱신 스케줄러, `billing_intents` 분리 (B-06, B-07) |
| 만료 | 읽기 시점 계산 | 만료 확정 잡 (B-09) |
| 요금 | `PLAN_CATALOG`와 `TOSS_*_AMOUNT_KRW` 두 곳 | 요금제 단일 테이블 (B-12) |

- Toss 정기결제를 인프라 전에 완성할지는 해결 계획 4-3 순서에 없다. 8절 열린 결정 4.

#### 권한 확인 (entitlement)

| 의존성 | 검사 | 실패 |
|---|---|---|
| `require_report_access` | PLUS·PRO 활성 | 403 |
| `require_chatbot_access` | PRO 활성 | 403 |
| `require_notification_access` | PLUS·PRO 활성 | 403 |

- `get_user_entitlements`는 `subscriptions`에서 `updated_at`이 가장 최근인 1건을 읽는다. `current_period_end`가 지났으면 읽는 시점에 `EXPIRED`로 본다. `CANCELED`이면서 `cancel_at_period_end`이고 기간이 남았으면 권한을 준다 [출처: API 공통 흐름].
- 발송 시점 재확인(N-10)도 같은 함수를 쓴다.

#### 데이터 모양

- `subscriptions`: `user_id`, `tier`, `status`, `provider`, `provider_subscription_id`, `current_period_start`, `current_period_end`, `cancel_at_period_end`, `canceled_at`, `ended_at`. unique(`provider`, `provider_subscription_id`).
- `billing_events`: `provider`, `provider_event_id`, `event_type`, `processed_status`, `subscription_id`, `user_id`, `payload_hash`, `normalized_summary`, `error_message`. unique(`provider`, `provider_event_id`).
- 근거: 가이드 4절.

#### 멱등

- 웹훅은 `(provider, provider_event_id)` 유일 제약으로 한 번만 처리한다. 응답은 중복·무시·실패도 200이다 [출처: API 9.7]. 결제사가 같은 이벤트를 다시 보내도 구독 전이는 1회다.

#### 관측

- `processed_status`별 개수(`processed`, `duplicate`, `ignored`, `failed`) [제안].
- 웹훅 처리 로그에 원문 본문을 남기지 않는다. `payload_hash`만 [제안].

#### 테스트

- 같은 failed 웹훅 동시 2건 → 구독 전이 1회 [출처: 해결 계획 PR-2].
- mock 사용자로 checkout(`success_url`을 다른 origin으로) → 서버 설정 URL로 돌아온다 [출처: 해결 계획 PR-2].
- 실행 안 함: 실제 Toss 호출 [출처: 해결 계획 7절].

#### 해결하는 ID

P0: B-01 · PR-0: B-11 · PR-2: B-03, B-04, B-05, B-08 · B 목록: B-02, B-06, B-07, B-09, B-10, B-12.

---

### 4(f). 인증

#### 지금

```
브라우저 ── Google Identity Services ──> credential (ID 토큰)
   │ POST /api/auth/google {credential}
   ▼
API: verify_oauth2_token (동기, 공개키를 네트워크로 받음, C-02)
     → users.google_sub로 찾기 → 없으면 email로 찾기 → google_sub 덮어쓰기 (C-03)
     → 신규면 환영 메일을 요청 안에서 동기 발송 (C-02)
     → create_access_token({"sub": id})  7일, iat/jti 없음 (C-04)
   ▼
브라우저: localStorage에 저장 (F-04). 401 처리 없음
```

- 근거: API 2.1, 분석 C-02~C-04, F-04.

#### 목표

```mermaid
sequenceDiagram
  participant B as 브라우저
  participant C as Caddy (같은 출처)
  participant A as API
  participant D as Postgres
  B->>C: POST /api/auth/google {credential}
  C->>A: 전달
  A->>A: ID 토큰 검증 (run_in_threadpool)
  A->>D: users 조회/생성, refresh_tokens INSERT (해시만)
  A-->>B: {access_token(15분)} + Set-Cookie refresh (HttpOnly, Secure, SameSite=Lax, Path=/api/auth)
  Note over B: access는 메모리에만
  B->>A: API 호출, Authorization: Bearer access
  A-->>B: 401 (access 만료)
  B->>A: POST /api/auth/refresh (쿠키 자동 전송, Origin 검사)
  A->>D: 토큰 해시 조회, 폐기, 새 토큰 INSERT (replaced_by 연결)
  A-->>B: 새 access + 새 refresh 쿠키
  B->>A: 원래 요청 재시도 1회
```

| 단계 | 내용 | PR |
|---|---|---|
| 계정 연결 | 기존 `google_sub`가 있고 다르면 409 | PR-2 (C-03, 승인 #2) |
| 검증 블로킹 | Google ID 토큰 검증을 `run_in_threadpool`로 | PR-7 (C-02) |
| 환영 메일 | 요청 안에서 보내지 않고 welcome 이벤트로 | PR-7 (C-02) |
| 401 처리 | `Authorization`을 보낸 요청의 401만 처리. 동시 401이 3개여도 logout·이동은 1번. `/login?next=…` | PR-6 (F-04 일부, F-18) |
| 토큰 구조 | access 15분(메모리) + refresh 14일(HttpOnly 쿠키), 회전, 재사용 탐지 | PR-11 |
| 로그아웃 | 행 폐기. "모든 기기에서 로그아웃"은 사용자 행 전체 폐기 | PR-11 |
| CSRF | `/api/auth/refresh`는 쿠키로 인증하므로 `SameSite=Lax` + `Origin` 검사 | PR-11 |
| 기계 인증 | ingest API를 고르면: 기계 토큰 1개, 서버는 해시만, 원문은 SSM·키체인, 회전 가능 | 인프라 (3.4절 ⓐ) |

- 값(15분, 14일)은 판단이다 [출처: 결정서 2.7].
- **전제: 프론트와 API가 같은 사이트여야 한다.** 다른 사이트면 `SameSite=None` 쿠키가 되고 브라우저가 막을 수 있다 [출처: 결정서 2.7]. 운영은 Caddy 같은 출처로 해결한다 [결정]. 로컬 개발은 Vite 개발 서버의 `/api` 프록시로 같은 출처를 만든다 [제안].
- 새로고침하면 메모리의 access가 사라진다. 앱 부팅 때 `/api/auth/refresh`를 한 번 불러 access를 다시 받는다 [제안].

#### 데이터 모양 [출처: 결정서 2.7]

```
refresh_tokens(id, user_id, family_id, token_hash, expires_at, revoked_at, replaced_by)
```

- `family_id`: 한 번의 로그인에서 시작된 토큰 사슬. 이미 바뀐 토큰이 다시 오면 그 family를 모두 폐기한다(재사용 탐지).
- 원문 토큰은 저장하지 않는다. 해시만 저장한다. DB가 유출돼도 토큰을 쓸 수 없다.

#### 실패 처리

| 상황 | 응답 |
|---|---|
| access 만료 | 401 → 프론트가 refresh 1회 후 재시도 |
| refresh 만료·폐기 | 401 → `/login?next=…` |
| 재사용 탐지 | family 전체 폐기 + 401 + 보안 로그 [제안] |
| `Origin` 불일치 | 403 [제안] |

#### 멱등

- 로그아웃은 멱등이다. 이미 폐기된 토큰으로 다시 불러도 204 [제안].
- refresh는 멱등이 **아니다**. 한 번 쓴 토큰은 다시 못 쓴다. 이것이 회전의 핵심이다. 그래서 프론트는 동시에 여러 refresh를 보내지 않게 하나로 묶는다 [제안]. 안 묶으면 두 번째 요청이 재사용 탐지에 걸려 정상 사용자가 로그아웃된다.

#### 관측

- 로그 이벤트 [제안]: `auth.login`, `auth.refresh`, `auth.reuse_detected`, `auth.logout`. 필드는 `user_id`, `family_id`, `outcome`. 토큰 원문·해시는 남기지 않는다. 기존 `core/log_sanitizer.py`를 거친다.

#### 테스트

- 회전: refresh 후 이전 토큰으로 다시 부르면 401 + family 폐기 [제안].
- 로그아웃 후 refresh 401 [제안].
- 프론트(Vitest): 401 핸들러 1회 호출, `next` 검증 [출처: 해결 계획 PR-6].
- 브라우저: 만료 토큰으로 새로고침 → `/login?next=…`로 **한 번** 이동, 루프 없음 [출처: 해결 계획 PR-6 시나리오 2].
- 다른 `google_sub` → 409 [출처: 해결 계획 PR-2].

#### 해결하는 ID

PR-2: C-03, C-09(409), C-18 · PR-6: F-04(401), F-14, F-18 · PR-7: C-02 · PR-11: C-04, F-04(완전판) [출처: 해결 계획 9절, 4-3].

---

### 4(g). 커뮤니티

#### 지금과 목표

| 동작 | 지금 | 목표 | PR |
|---|---|---|---|
| 댓글 작성 | 길이 제한 없음 (H-05). 숫자 키를 PK로 먼저 해석 (H-11). 캐시에만 있는 자산을 자동 생성, 경합 미처리 (H-12) | 1~1000자. 자산 경로는 ticker로만. Asset 생성은 `ON CONFLICT` | PR-3, PR-7 |
| 목록 | 페이지네이션 없음, likes×reports 이중 outer join (H-03). `reports_count` 공개 (H-17) | 카운트 서브쿼리(응답 모양 유지). 숨긴 댓글 제외. `reports_count` 비공개 | PR-7, PR-3b, PR-8 |
| 좋아요 | `POST …/like` 토글. SELECT 후 INSERT/DELETE, 경합 시 500 (H-01) | `PUT …/like`(좋아요 상태로), `DELETE …/like`(취소 상태로). `ON CONFLICT DO NOTHING` | PR-7 (승인 #8) |
| 신고 | 사유를 받지 않음 (F-06). 100건이면 댓글과 신고 기록을 하드 삭제 (H-02) | body `{reason}`(`spam`, `abuse`, `misinformation`, `other`). 100건이면 `hidden_at`을 채워 숨김. 신고 기록 보존. 화면에 `already_reported` 표시 | PR-3b |
| 시각 | 댓글·신고만 KST, 나머지 UTC (C-14) | 모두 `timestamptz` UTC | B 목록 |
| 페이지네이션 | 없음 | — | B 목록 (H-03) |
| 관리자 검토 큐 | 없음 | — | 범위 밖 (B) [출처: 해결 계획 4-2] |

- 좋아요를 PUT/DELETE로 바꾸는 이유: 토글은 같은 요청을 두 번 보내면 결과가 뒤집힌다. 네트워크 재시도가 좋아요를 취소할 수 있다. PUT/DELETE는 몇 번 보내도 같은 상태로 수렴한다(멱등).

#### 데이터 모양 (PR-3b 마이그레이션) [출처: 해결 계획 4-2]

```
comments.hidden_at          timestamptz NULL
comment_reports.reason      문자열 enum: spam | abuse | misinformation | other
comment_reports.created_at  (추가)
```

- `main.py`의 `REQUIRED_*` 검사 목록도 같이 고친다. 스키마 소스가 넷이라(C-05) 하나만 고치면 기동 검사가 틀린다 [출처: 해결 계획 PR-8·4-2].

#### 실패 처리

- 닉네임 미확정 작성 → 403 `{"detail": {"code": "NICKNAME_REQUIRED", ...}}` (지금과 같다).
- 본인 댓글 신고 → 400. 재신고 → `already_reported` (지금과 같다).
- 동시 좋아요·신고 → 500 대신 성공 [출처: 해결 계획 PR-7 "같은 좋아요 동시 2건 → 500 없음"].

#### 멱등

- 좋아요 PUT/DELETE, 신고(복합 PK + `ON CONFLICT DO NOTHING`)가 멱등이다.
- 숨김: `hidden_at`이 이미 있으면 다시 쓰지 않는다 [제안].

#### 관측

- 숨김 발생 로그(`comment_id`, `reports_count`) [제안]. 운영자가 숨김을 되돌릴 근거가 된다.

#### 테스트

- **커뮤니티 API 테스트는 지금 0개다** [출처: 결정서 4.3]. 그래서 HTTP 계약 테스트 묶음을 커뮤니티부터 채운다. pytest + httpx로 `BASE_URL`에 요청하는 블랙박스 테스트다. A에서는 회귀 방지망이고, B에서는 FastAPI와 Spring이 같은 계약을 지키는지 증명하는 도구다 [출처: 결정서 4.3].
- 같은 좋아요 동시 2건 → 500 없음 [출처: 해결 계획 PR-7].
- 신고 100건 시드 → 목록에서 사라지고 신고 행은 남는다 [제안].

#### 해결하는 ID

PR-3: H-05, H-11 · PR-3b: H-02, F-06, H-17 일부 · PR-7: H-01, H-03(조인), H-12 · PR-8: H-17 · B 목록: H-03(페이지네이션), C-14 [출처: 해결 계획 9절, 4-2].

---

## 5. 기능 목록

사용자가 보는 기능 전부다. 현재 상태는 점검 보고서와 API 레퍼런스 기준이다.

| 기능 | 현재 상태 | 목표 상태 | 들어가는 단계/PR |
|---|---|---|---|
| 홈 지수·환율 카드 | 동작. 공급자 실패 시 `0.00 / 0.00%`. mock과 live 구분 없음 | 실패 시 직전 값 + 기준 시각. mock은 "예시 데이터" 배지 | PR-1, PR-5a |
| 홈 뉴스 | 동작. 키가 없으면 전부 demo 문구 | 출처·기준 시각 표시 | PR-5a, PR-12 |
| 카테고리 목록 `/category/:type` | 동작. mock에 "거시 지표" 배지 오표시 | 출처 배지 | PR-5a |
| 시장 스냅숏 `/market/:ticker` | 동작. live 실패 시 빈 차트 [추정, 점검 11절] | 직전 값 유지, 출처 표시 | PR-1, PR-5a |
| 자산 상세 시세 | 동작. 단일 자산을 보려고 전체 목록을 받음 (F-07) | 같다. 단건 API는 B 목록 | PR-1, PR-5a, B |
| 자산 상세 최신 뉴스 | 동작. 실패도 "갱신됨" | `fresh`/`stale`/`unavailable` 표시 | PR-5a |
| AI 리포트 조회 (PLUS·PRO) | 동작. 자산 이동 시 다른 자산 상태 (F-02). `metadata` 항상 `{}` | 티커별 상태 초기화, `quality_status`·`data_as_of` 표시 | PR-6, PR-5a |
| 리포트 품질 배지 | 없음 | "자동 검증만 통과" 배지 (화면·챗봇·digest) | PR-4, PR-5b |
| 리포트 데이터 출처 | 없음 | "데이터: Yahoo Finance via yfinance" + 기준 시각 | PR-4 |
| 리포트 생성 | 서버 스케줄러가 6시간마다 | 로컬 CLI만. 사용자 유발 경로 없음 | PR-4, PR-12 |
| Google 로그인 | 동작. 가입 시 동기 메일이 서버를 막음 | 검증은 스레드풀, 메일은 이벤트 | PR-2, PR-7 |
| 로그인 후 원래 화면 복귀 | 항상 `/`로 이동 (F-18) | 검증된 `next`로 | PR-6 |
| 세션 유지·만료 | 7일 토큰, 만료 처리 없음 | 15분 access + 14일 회전 refresh. 만료 시 자동 갱신 | PR-6, PR-11 |
| 로그아웃 | 프론트 상태만 지움. 챗봇 대화 남음 (F-10) | 서버 토큰 폐기 + 상태 정리. 모든 기기 로그아웃 | PR-6, PR-11 |
| 닉네임 설정 | 동작. 경합 시 500 가능 (C-09) | 경합 시 409 | PR-2 |
| 즐겨찾기 | 동작. 대소문자 중복 (C-10), 롤백 없음 (F-09) | 정규화, `ON CONFLICT`, 실패 시 롤백 | PR-6, PR-7 |
| 댓글 작성·수정·삭제 | 동작. 길이 제한 없음 | 1~1000자 | PR-3 |
| 좋아요 | 동작(토글). 동시 요청 500 | PUT/DELETE, 경합 안전 | PR-7 |
| 신고 | 사유 미전송, 100건이면 하드 삭제 | 사유 저장, 소프트 숨김, `already_reported` 표시 | PR-3b |
| 챗봇 (PRO) | 규칙 경로 동작. 의도 오판정, 사이트 안내 거절, 상한 없음 | 규칙 표, 안내 의도, 일일 30회 상한 | PR-3, PR-3b |
| 요금제 보기 | 동작 | 같다 | — |
| 결제 (mock) | 데모 전용 | 같다. 데모 환경에서만 | — |
| 결제 (Toss 정기결제) | 인증 페이지까지. 확정 501 | 미정 | 8절 열린 결정 4 |
| 구독 해지 | API만 있고 UI 없음 | 마이페이지 해지 버튼 | PR-6 [출처: 해결 계획 4-3 표] |
| Telegram 연결·해제 | 동작 | 같다 | — |
| 이메일 연결·해제 | 동작 | 같다 | — |
| 외부 채널 수신 토글 (Telegram, Email) | 동작 | 같다 | — |
| 정시 다이제스트 | 동작(스케줄러 켤 때). OFF여도 발송 | 토글 존중, 조용한 시간 존중 | PR-2 |
| 조용한 시간·시간대 | 저장만, 검증 없음, 화면 없음 | 검증, 발송 시점 판정, 화면 컨트롤 | PR-2, PR-9 |
| 가격 변동 알림 | 코드만 있고 스케줄 없음, 화면 없음 | 10분 평가, 임계값·쿨다운, 화면 토글 | PR-9 |
| 뉴스 알림 | 같다 | 같다. 티커 공유 스냅숏 문제 수정 | PR-9 |
| 새 리포트 알림 | 같다 | 미정 | 8절 열린 결정 7 |
| 가입 환영 메일 | 동작. 요청 안에서 동기 발송 | 이벤트로, 최대 1분 지연 (승인 #11) | PR-7 |
| 채널 연결 환영 메시지 | 동작 | 같다 | — |
| 앱 내 알림함 | 없음 (문구만 있음) | 종 아이콘, 안 읽은 수, 목록, 읽음 | PR-10 |
| 테스트 알림 | 라우트된 화면 없음. 다른 사용자 것도 보냄 | 본인 것만. 화면 노출 여부는 알림함과 함께 정함 [제안] | PR-2, PR-10 |
| 없는 경로 | 헤더만 있는 빈 화면 [추정] | 404 화면 | PR-6 |
| 오류 메시지 | 422 배열이 그대로 렌더될 수 있음 (F-03) | 인터셉터 한 곳에서 문장으로 | PR-6 |

---

## 6. 단계별 실행 계획

### 6.0 공통: 검증 사다리

모든 단계는 검증으로 끝난다. 다음 단계는 앞 단계가 초록일 때만 시작한다(Sequence Work into Verifiable Units).

| 층 | 무엇 | 명령·도구 | 근거 |
|---|---|---|---|
| L1 정적 | lint, build | `npm run lint`, `npm run build` | 해결 계획 7절 |
| L2 단위 | 백엔드·프론트 단위 테스트 | `python -m pytest -q -p no:cacheprovider` (기준 252 passed), `npx vitest run`(PR-6부터) | 해결 계획 7절 |
| L3 통합 | 실제 Postgres에서 동시성 | `pytest -m postgres`, `docker compose up -d db` | 해결 계획 PR-7 |
| L4 계약 | 프레임워크를 모르는 HTTP 블랙박스 테스트 | pytest + httpx, `BASE_URL` | 결정서 4.3 |
| L5 실기동 | 실제 앱을 띄우고 시드·요청·브라우저·DB 확인 | **verify-ai-invest 스킬** (제작 중) | 아래 |
| L6 형식 검증 | 단계의 종료 조건을 하나씩 대조 | **형식 검증 스킬** | 아래 |

- **verify-ai-invest 스킬**: 지금 다른 작업 트리(`.claude/worktrees/agent-a7c9196f667fd72bd/.claude/skills/verify-ai-invest/`)에서 만들고 있다. 스크립트는 `env.sh`, `doctor.sh`, `launch.sh`, `serve_backend.py`, `seed.py`, `api.py`, `browse.py`, `db.py`다 [코드: 파일 목록만 확인, 내용은 읽지 않음]. 이름으로 보아 환경 점검 → 기동 → 시드 → API 호출 → 브라우저 조작 → DB 확인을 한 묶음으로 돌린다 [추정]. 점검 보고서가 scratchpad에서 손으로 한 일(`run_server.py`, `seed.py`, `probe.py`)을 재실행 가능한 도구로 만든 것이다(Build the Lever).
- **형식 검증 스킬**: 이 문서를 쓰는 시점에 저장소에서 정의를 찾지 못했다 [미확인]. 이 문서는 그것을 "각 단계 종료 조건 표를 입력으로 받아, 조건마다 증거(명령 출력, 테스트 이름, 스크린숏)를 붙이고 빠진 것을 실패로 내는 단계"로 가정한다 [추정]. 정의가 정해지면 이 절을 고친다.
- 실행하지 않는 것: 실제 OpenAI·Gmail·Telegram·Toss 호출, 운영 DB 마이그레이션 [출처: 해결 계획 7절].
- 사용자 검토 후 병합: PR-4, PR-5b, PR-6, PR-8 [출처: 해결 계획 3절]. 화면이나 리포트 판정이 바뀌기 때문이다.
- PR마다 `wiki/interview/AI-Invest/` 꼬리질문 자료를 갱신한다 [출처: 결정서 4.4, Portfolio CLAUDE.md 6절]. 아래 "배우는 것"이 그 재료다.

### 6.1 PR-0 — 승인이 필요 없는 코드 삭제

- **목표**: 고치기 전에 지운다(Subtract Before You Add). 옮길 코드와 읽을 코드를 줄인다.
- **상태**: 진행 중. 브랜치 `pr-0/dead-code-cleanup`에 `graph.py`, `nodes.py`, `state.py`, `ai_service.py`, `price_providers.py`, `market_service.py`, `macro_service.py`, `payment_service.py`, `config.py`, 프론트 스토어 변경이 있다 [코드: git status].
- **변경**: R-09 `MemorySaver` 제거, R-16 쓰기만 하는 State 필드와 플래그, R-17·H-15 주석·이름, M-12 Stooq 경로, M-13 live 판정 하나로, M-16, B-11, C-12 일부, F-15, F-16. N-07 삭제는 **취소**됐다(PR-9에서 연결) [출처: 해결 계획 PR-0].
- **진입**: 없음.
- **종료**: 동작 변화 없음. 252 테스트 통과(지운 테스트는 목록으로 기록). `uvicorn` 기동 뒤 `/health`, `/api/market/prices`가 기동 전과 같은 키. 줄 수 감소 기록.
- **검증**: L1, L2, L5(기동·키 비교).
- **위험**: 쓰이는 코드를 지운다. N-07 취소가 실제 사례다. 지우기 전에 호출자를 grep하고, 계획이 바뀌면 삭제 목록부터 다시 본다.
- **배우는 것**: "삭제가 안전하다"를 증명하는 방법. 호출자 검색, 테스트, 기동 전후 응답 비교.

### 6.2 PR-CI — GitHub Actions

- **목표**: 이후 모든 PR이 같은 검증을 자동으로 받는다. 엔터프라이즈 항목 ① [출처: 해결 계획 4-3].
- **지금**: `.github/workflows/backend-tests.yml` 하나. SQLite, Python 3.13, 더미 env로 pytest만 돈다 [코드].
- **2026-12-20 갱신**: `pr-ci/github-actions` 브랜치에서 `ci.yml`(작업 4개: `backend` 3.12·3.13, `backend-lint`, `backend-postgres`, `frontend`)로 바꿨다. 세부는 `docs/harness/records/project/pr-ci-plan-2026-12-20.md`.
- **변경**:
  - 프론트 job: `npm ci`, `npm run lint`, `npm run build`.
  - Postgres 서비스 컨테이너 job: `pytest -m postgres` [출처: 해결 계획 4-3. PR-7 본문은 이 job을 PR-7에서 추가한다고 적었다. 10절 불일치 4].
  - 테스트 격리: 셸의 `ENVIRONMENT`·`ENABLE_AI_REPORT_GENERATION`이 기본값 검사 테스트에 새는 문제(점검 0절 NEW)를 고친다 [제안: 이 PR에 넣는다. CI 결과가 실행 환경에 따라 바뀌면 CI를 믿을 수 없기 때문이다].
- **진입**: PR-0 병합.
- **종료**: PR에서 백엔드·Postgres·프론트 세 검사가 초록. 일부러 실패하는 커밋을 하나 올려 빨간색이 되는 것을 확인하고 되돌린다 [제안].
- **검증**: L1, L2, L3의 자동화 그 자체.
- **위험**: Postgres job이 아직 `-m postgres` 테스트가 없어 빈 통과가 된다. PR-7 전까지는 0건 실행을 실패로 보지 않되 기록한다 [제안].
- **배우는 것**: CI 서비스 컨테이너, 테스트 마커, 환경변수 격리. "CI가 초록이면 무엇이 보장되나"에 답할 수 있다.

### 6.3 PR-1 · PR-2 · PR-3 · PR-3b — 정확성

PR-0 뒤 서로 독립이다. 만지는 파일이 겹치지 않게 나눴다 [출처: 해결 계획 3절].

| PR | 목표 | 핵심 변경 | 종료 조건 |
|---|---|---|---|
| PR-1 시세 | 공급자 하나가 0을 줘도 직전 정상값 유지 | 판정 위치를 `_collect_prices_group` 한 곳으로. 0·빈 결과 캐시 금지는 스냅숏·history 캐시만. KRW=X 등락 `null`. 티커 대문자 정규화 | 0을 주는 가짜로 두 번 실행해도 직전 값. 키를 일부러 비운 티커 카드가 0이 아니라 "직전 값" 또는 "데이터 없음" |
| PR-2 알림·결제·인증 | 사용자 피해가 있는 규칙 버그 | N-08 digest 토글, 조용한 시간·시간대 검증과 판정(4-3 표), N-05 `/test` 본인 것만, N-10 발송 직전 권한(welcome 제외), N-11, B-03·B-04·B-05·B-08, C-03 409, C-09 409, C-15 세션, C-18 GET이 행을 만들지 않음 | 해결 계획 PR-2 단위 5건 + mock checkout 리다이렉트 실기동 |
| PR-3 챗봇·커뮤니티 입력 | 의도 판정과 입력 경계 | 규칙 표 + 단어 경계, 알려진 티커 교차 확인, LLM 앞 비금융 필터, 수치 가드 포맷, 사이트 안내 의도, `role` Literal, 댓글 1~1000자, 자산 경로는 ticker로만 | 대표 질문 표 통과. LLM 끈 실기동 5문항 |
| PR-3b 스키마 | 신고 처리와 챗봇 사용량 | Alembic: `comments.hidden_at`, `comment_reports.reason`·`created_at`, `chat_usage_daily`. 소프트 숨김, 사유 전송, `already_reported` 표시, 일일 상한 적용. `REQUIRED_*` 목록 갱신 | 버릴 Postgres에서 `alembic upgrade head` → `downgrade -1` → `upgrade head`. 상한 초과 시 LLM 0회 |

- **진입**: PR-0, PR-CI.
- **검증**: 각각 L2. PR-3b는 L3(마이그레이션 왕복). 모두 L5 실기동 1회.
- **위험**:
  - PR-2가 넓다(12개 ID). 리뷰가 어렵다. 커밋을 ID 묶음별로 나눈다 [제안].
  - PR-3과 PR-3b 순서: 상한 로직(H-04)은 PR-3에, 테이블은 PR-3b에 적혀 있다(10절 불일치 9). 상한 적용을 PR-3b로 옮긴다 [제안].
  - C-09 `lower(nickname)` 유니크 인덱스는 승인 #4가 "중복 조회 후 결정"이다. 대소문자만 다른 기존 중복이 있으면 마이그레이션이 실패한다.
- **배우는 것**: 조건부 UPDATE와 rowcount로 동시성 막기(B-03). `IntegrityError`를 "중복"으로 단정하지 않는 이유(B-04). 규칙 표로 분기를 데이터로 바꾸기(Model the Domain). 마이그레이션 왕복 검증.

### 6.4 PR-4 · PR-5a · PR-5b — AI 품질

| PR | 목표 | 핵심 변경 | 종료 조건 |
|---|---|---|---|
| PR-4 게이트 + yfinance | 게이트가 LLM 출력으로 LLM을 검증하지 않게 | 단계 0 yfinance 수집기와 `REPORT_DATA_PROVIDER`, 생성 CLI. 단계 1 `gate_replay.py` 기준선. 단계 2 M-08. 단계 3 R-03 + 프롬프트. 단계 4 R-02. 단계 5 `sanitized_unreviewed`. 단계 6 외부 텍스트 데이터 블록. 단계 7 R-07·R-08·R-14, R-05·R-20 `utcnow()`. 단계 8 R-18 docstring | 자산군별 통과/차단 표 4벌. 사용자가 표를 보고 병합 (승인 #1) |
| PR-5a 출처 | 화면 숫자의 출처와 시각 | `source`·`as_of`, `source_status` enum, `metadata` 화이트리스트 2개, demo 배지, ReportCard enum 분기 | 계약 테스트. live 밖 티커에 배지, live에는 없음 |
| PR-5b 품질 배지 | `sanitized_unreviewed`를 세 곳에 표시 | ReportCard 배지, 챗봇 답변·digest 문구 한 줄 | 시드 1건으로 세 곳 확인 |

- **진입**: PR-4는 PR-0·PR-1 뒤(0 고착이 고쳐진 입력으로 비교해야 한다). PR-5b는 PR-4·PR-5a·PR-6 뒤 [출처: 해결 계획 3절].
- **검증**: L2(게이트 단위 테스트 `test_ai_report_quality_gate` 39개 [출처: 결정서 4.3] + 새 사례), `gate_replay.py` 표, L4(응답 계약), L5(시드 리포트로 화면 확인). 실제 LLM은 부르지 않는다.
- **위험**:
  - 차단이 늘면 리포트가 안 나온다. 표에서 차단이 늘면 결정적 거시값을 `report_facts`에 먼저 넣는다 [출처: 해결 계획 PR-4 단계 3].
  - 재시도가 늘어 비용이 는다. 토큰 기록을 이 PR에서 시작한다 [제안].
  - yfinance 응답 형식 변경. 기록된 응답으로 단위 테스트를 돌리고, 실패는 차단으로 둔다.
- **배우는 것**: LLM 평가 파이프라인에서 "근거 집합"을 결정적 데이터로 한정하는 이유. 생존 편향이 있는 비교 표를 어떻게 해석하나. `pass`라는 이름이 사실과 다를 때의 위험.

### 6.5 PR-6 — 프론트 상태·오류

- **목표**: 화면이 다른 자산의 상태를 보이거나, 오류 배열을 그대로 그리거나, 401에서 멈추지 않게.
- **변경**: `key={ticker}`와 effect 분리·`AbortController`(F-02, F-08), 인터셉터 한 곳의 오류 정규화(F-03), `Authorization`을 보낸 요청의 401만 처리하고 1회만 이동(F-04, F-18), 401·403과 5xx 구분(F-11), 로그아웃 시 챗봇 정리(F-10), 즐겨찾기 서버 기준·롤백(F-09), `next` 검증과 404 라우트(F-14), 신고 사유 UI(F-06), 해지 버튼, Vitest(F-19), UI/UX 상위 추천 [출처: 해결 계획 PR-6, 4-3].
- **진입**: PR-0.
- **종료**: lint·build·vitest 초록. 브라우저 시나리오 5개 [출처: 해결 계획 PR-6]: A→B→A 이동, 만료 토큰 새로고침 1회 이동, `next=//evil.example` 차단, 빈 닉네임 422 문장, 로그인 후 `next` 복귀.
- **검증**: L1, L2(Vitest), L5(verify-ai-invest의 브라우저 스크립트로 시나리오 재실행).
- **위험**: 순환 import(`authStore → favoriteStore → apiClient → authStore`). `apiClient`는 `setUnauthorizedHandler(fn)`만 내보내고 `App.jsx`가 등록한다 [출처: 해결 계획 PR-6].
- **배우는 것**: React 상태가 라우트 파라미터를 따라 초기화되는 방법, 요청 취소, 인터셉터로 한 곳에서 오류 처리하기.

### 6.6 PR-7 → PR-9 → PR-10 — 알림 완성

| PR | 목표 | 핵심 변경 | 종료 조건 |
|---|---|---|---|
| PR-7 발송 동시성·블로킹 | 같은 알림을 두 번 보내지 않고, 외부가 느려도 서버가 멈추지 않게 | `SKIP LOCKED` 1건 집기 + 임대, httpx, Gmail 토큰 캐시, welcome 이벤트화, Google 검증 스레드풀, R-13 분기 삭제, `ON CONFLICT` 5곳, 좋아요 PUT/DELETE, 카운트 서브쿼리 | 20건 각 1회 발송(Postgres), 임대 재집기, `/health` p95 ≤ 100ms(지연 Gmail 8초 상황, 기준선 먼저) |
| PR-9 가격·뉴스 알림 | 광고된 알림 유형이 실제로 온다 | `evaluate_notifications`를 10분 잡으로 연결, 티커 공유 스냅숏 문제 수정(4(c)), MyPage에 토글·임계값·조용한 시간 컨트롤 | 단위 테스트 4종(4(c) 테스트 표), 실기동에서 가짜 시세 변동 → 이벤트 생성 → 가짜 발송 기록 |
| PR-10 알림함 | 무료 사용자에게 약속한 앱 내 알림 | `read_at` 마이그레이션, 목록·읽음 API, 헤더 종 아이콘과 패널 | E2E: 이벤트 시드 → 안 읽은 수 → 읽음 → 0 |

- **진입**: PR-7은 PR-2 뒤(N-05·N-10 규칙이 먼저). PR-9는 PR-1(가격 정확성)과 PR-7 뒤. PR-10은 PR-9 뒤(이벤트 종류가 다 생긴 뒤 화면을 만든다).
- **검증**: L2, L3(PR-7 동시성), 성능 측정(PR-7), L5.
- **위험**:
  - 최소 한 번 발송이라 프로세스가 발송 직후 죽으면 한 번 중복될 수 있다. 사용자에게 같은 메시지가 두 번 갈 수 있음을 받아들였다 [출처: 해결 계획 PR-7].
  - PR-8의 C-13(테이블 drop)이 PR-9가 쓰는 `asset_notification_snapshots`를 지우려 한다(10절 불일치 8).
  - 성능 기준 100ms는 기준선을 재기 전 값이다. 기준선이 이미 낮으면 테스트가 개선을 증명하지 못한다. 기준선을 먼저 잰다(Explain the Number).
- **배우는 것**: outbox 패턴, `SKIP LOCKED`, 임대와 재시도, 최소 한 번 vs 정확히 한 번, async 안의 동기 I/O가 왜 서버 전체를 막나, `ON CONFLICT`로 경합 없애기.

### 6.7 PR-11 — refresh 토큰과 rate limit

- **목표**: 토큰 유출에 대응할 수 있게. 엔터프라이즈 항목 ②.
- **변경**: 4(f)의 목표 전부. `refresh_tokens` 마이그레이션, `/api/auth/refresh`·`/logout`·`/logout-all` [제안: 경로 이름], 프론트 access 메모리 보관과 부팅 시 refresh, 동시 refresh 묶기. rate limit은 로그인, 댓글 작성, 좋아요, 신고, 채널 연결 요청에 [제안]. 방식은 8절 열린 결정 9.
- **진입**: PR-6(401 처리 구조가 먼저 있어야 refresh로 바꾸기 쉽다).
- **종료**: 회전·재사용 탐지·로그아웃 테스트 통과. 브라우저: 15분 뒤에도 끊김 없이 동작하고, 로그아웃 뒤 다른 탭도 다음 요청에서 로그인으로 간다 [제안].
- **검증**: L2, L4(쿠키 포함 계약), L5.
- **위험**:
  - B로 가면 Spring Security로 다시 만든다. 결정서는 이 작업을 A·B 결정 **뒤**에 하라고 했다(10절 불일치 3). 해결 계획 4-3은 인프라 **전**에 두었다. 4-3이 더 나중 결정이라 이 문서는 4-3을 따른다. 그 대신 테이블·쿠키 속성·회전 규칙을 언어와 무관한 명세로 남겨 B에서 재사용한다.
  - 로컬 개발에서 같은 출처가 아니면 쿠키가 안 간다. Vite 프록시로 해결한다 [제안].
- **배우는 것**: 토큰 수명과 폐기 가능성의 균형, HttpOnly·SameSite·Secure의 각각의 의미, 재사용 탐지, CSRF가 쿠키 인증에서만 문제가 되는 이유.

### 6.8 PR-12 — 로컬에서 API·워커 분리

- **목표**: 1.3절 "구조 먼저"의 실현. 엔터프라이즈 항목 ③.
- **변경** [출처: 결정서 5절 Phase 2의 1~4번 중 로컬 부분, 해결 계획 4-3]:
  - 워커 진입점 `python -m app.worker`. API는 `ENABLE_SCHEDULER=false`로 고정.
  - `market_quotes`·`market_news` 테이블로 메모리 캐시를 바꾼다. 워커가 쓰고 API가 읽는다.
  - 알림 평가·다이제스트·발송을 워커로 옮긴다.
  - `worker_heartbeats` 테이블과 `/health/ready`(DB 연결 + 하트비트 나이) [출처: 결정서 2.12]. `/health`는 지금처럼 생존만.
  - 구조화 로그(JSON, `request_id`)와 운영 신호 3개(하트비트, 발송 적체, 시세 신선도) [출처: 결정서 2.12].
  - `docker-compose.yml`에 `api`, `worker` 서비스 추가 [제안]. 지금은 `db` 하나뿐이다 [코드].
  - 리포트 생성기는 워커에 넣지 않는다. compose의 Postgres를 `DATABASE_URL`로 가리키는 로컬 CLI로 둔다.
  - `ENABLE_DB_SCHEMA_BOOTSTRAP=false`로 두고 마이그레이션을 기동과 분리한 일회성 명령으로 돌린다 [출처: 결정서 2.11 5번]. C-05의 완전 해결(스키마 소스 하나)은 이 PR에서 시작한다 [제안].
- **진입**: PR-7·PR-9·PR-10(옮길 알림 코드가 완성된 뒤), PR-11.
- **종료** [출처: 결정서 5절 Phase 2 검증 중 로컬 항목]:
  - API를 재시작해도 `/api/market/prices`가 비지 않는다.
  - 워커를 멈추면 `/health/ready`가 실패한다.
  - API 프로세스를 2개 띄워도 다이제스트가 한 번만 만들어진다 [제안].
  - 같은 리포트를 두 번 저장해도 1건이다.
- **검증**: L3, L4(분리 전후 같은 계약), L5(compose로 전체 기동).
- **위험**:
  - 분리 직후 API와 워커가 서로 다른 설정을 읽는다. 프로세스별 플래그 표(7절)를 먼저 만든다.
  - 캐시가 DB로 가면 읽기 지연이 는다. 측정해서 병목일 때만 API 쪽 짧은 TTL 캐시를 붙인다 [출처: 결정서 2.5].
- **배우는 것**: 프로세스 경계를 긋는 기준(누가 쓰고 누가 읽나), 하트비트와 readiness의 차이, 구조화 로그.

### 6.9 PR-8 — 승인이 필요한 삭제·계약 변경

- 해결 계획 4-3 표에 위치가 없다(10절 불일치 5). 다른 PR과 독립이다 [출처: 해결 계획 3절].
- **위치 제안**: PR-12 **전**. 옮길 코드가 준다 [출처: 결정서 4.5 "옮길 코드가 준다"].
- **변경 후보**: C-11 생성 라우트, H-14·F-17 비로그인 분기와 스키마 필드, H-17 `reports_count`, F-13 라우팅 안 된 파일과 `recharts`, C-12 `API_V1_STR`, M-09 네이버 스크래핑, C-09 인덱스(승인 #4 조건부). 테이블 drop은 이전 때로 미룬다 (승인 #5).
- **먼저 고칠 것**: 삭제 목록에서 PR-9·PR-10과 충돌하는 항목을 뺀다. `asset_notification_snapshots`(PR-9가 씀), `NotificationsSettings.jsx`의 토글 화면 중 PR-9가 재사용할 부분 [제안], `/api/notifications/history`(PR-10 후보).
- **검증**: L1, L2, L4(지운 라우트가 404).
- **배우는 것**: 공개 계약을 지울 때의 절차(호출자 확인, 승인, 한 물결에 삭제).

### 6.10 인프라 단계

- **진입**: PR-12 종료 조건 통과. 3.4절 적재 경로 결정. 8절 열린 결정 1.
- **목표**: A가 AWS에서 돈다. 엔터프라이즈 항목 ④.
- **변경** [출처: 결정서 2.9~2.13, 5절 Phase 0·2]:
  1. 계정: 루트 MFA, 관리자 사용자, AWS Budgets 월 $20 알림, 콘솔 Credits 페이지에서 만료일 확인.
  2. Terraform(S3 상태): 기본 VPC 퍼블릭 서브넷, 보안그룹(80·443만), EC2 `t4g.small`과 인스턴스 프로파일, 탄력적 IP, 백업 S3 버킷, SSM 파라미터 이름, GitHub OIDC 공급자와 배포 역할, 예산 알림. NAT 게이트웨이 없음.
  3. 이미지: API·워커 arm64 빌드 → GHCR(태그 = 커밋 SHA).
  4. 운영 compose: Caddy(TLS, 정적 프론트, `/api` 프록시), API, 워커, Postgres 15.
  5. 배포: main 병합 → OIDC로 역할 → SSM Run Command `docker compose pull && up -d` → `/health/ready` 확인 → 실패면 직전 SHA. 마이그레이션은 일회성 명령으로 먼저.
  6. 시크릿: SSM Parameter Store `SecureString`. 22번 포트 닫음. 접속은 SSM Session Manager.
  7. 백업: 매일 `pg_dump` → S3. 복원 연습 1회를 기록으로.
  8. 관측: OTel SDK → Grafana Cloud Free, CloudWatch 기본 EC2 지표와 상태 검사 알람.
  9. 적재 경로: 3.4절에서 고른 방식.
- **종료** [출처: 결정서 5절 Phase 2 검증]: 재시작 후 시세 유지, 워커 정지 시 readiness 실패, 같은 리포트 두 번 적재 1건, 실기기 메모리 재측정(합계 1,600 MiB를 넘으면 RDS 재검토), 백업을 새 DB에 복원, 배포·헬스 확인·의도적 실패 시 되돌림을 한 번씩.
- **검증**: `terraform plan`이 PR에 붙는다. L5를 운영 URL에 대해 돌린다(쓰기 없는 시나리오만) [제안].
- **위험**:
  - 서울 리전 단가를 확인하지 않았다. `apply` 전에 가격 계산기로 확인한다 [출처: 결정서 3.4].
  - 크레딧 만료가 6개월인지 12개월인지 문서끼리 다르다 [출처: 결정서 1.4].
  - 무료 플랜에서 SSM 등 서비스별 사용 가능 여부를 확인하지 않았다 [출처: 결정서 6절].
  - 5개월차에 유료 전환을 정한다. 안 하면 계정과 데이터가 지워진다 [출처: 결정서 7절 질문 5].
- **배우는 것**: IaC, OIDC로 장기 키 없이 배포하기, SSM, 백업은 복원해 봐야 백업이라는 것, 실측 메모리로 인스턴스 크기를 정하는 법.

### 6.11 B 결정 지점

- **질문**: API를 Spring Boot(Java)로 옮기겠는가 [출처: 결정서 7절 질문 1].
- **판단 재료**:
  - A가 AWS에서 돈다.
  - 사용자가 Phase 2까지의 PR을 스스로 설명할 수 있다.
  - 실기기 메모리 여유(B는 A보다 200~250 MiB 더 쓴다 [출처: 결정서 3.3, 추정 포함]).
  - B 비용: 테스트 78~106개, 엔드포인트 약 38개, 추가 PR 9개 안팎 [추정, 출처: 결정서 4.3].
- **예라면** [출처: 결정서 5절 Phase 3b]: Spring 골격·Flyway 기준선·Gradle·Testcontainers·CI → 인증(refresh 명세 재사용) → 도메인별 이전(각 PR에서 L4 계약 테스트를 Spring에 대해) → 전부 통과하면 Caddy 대상을 바꾸고 같은 물결에 FastAPI API 삭제. 워커는 남는다.
- **아니오라면**: A에서 마무리한다. PR-11이 이미 refresh를 만들었으므로 결정서의 Phase 3a는 할 일이 없다.
- **배우는 것**: 같은 HTTP 계약을 두 구현이 지키는지 증명하는 법(계약 테스트), 한 번에 전환하기(두 API를 오래 공존시키지 않기).

---

## 7. 횡단 관심사

### 7.1 설정과 시크릿

- 모든 설정은 `core/config.py`의 `Settings`다. 환경변수 이름이 필드 이름과 같다. `settings`는 import 시점에 검증한다 [출처: 가이드 5절·7.5].
- `ENVIRONMENT` 기본값은 `production`이다. 로컬은 `.env`에 `development`를 둔다 [출처: 가이드 7.5].
- 로컬: 커밋하지 않는 `.env`. 운영: SSM Parameter Store `SecureString`을 인스턴스 역할이 읽어 컨테이너 환경으로 넘긴다 [출처: 결정서 2.13].
- 프로세스별 플래그 [제안]:

| 플래그 | API | 워커 | 로컬 생성기 |
|---|---|---|---|
| `ENABLE_SCHEDULER` | false | true | false |
| `ENABLE_MARKET_WARMUP` | false | true | false |
| `ENABLE_NOTIFICATION_SCHEDULER` | false | true | false |
| `ENABLE_AI_REPORT_GENERATION` | false | false | true |
| `OPENAI_API_KEY` | 챗봇용 | 없음 | 있음 |
| `REPORT_DATA_PROVIDER` | — | — | `yfinance` |
| 공급자 키(FMP 등) | 없음 | 있음 | 없음 |

- 로그에 비밀을 남기지 않는다. `core/log_sanitizer.py`와 `redact_secrets`를 거친다.

### 7.2 마이그레이션

| | 지금 | A 목표 | B |
|---|---|---|---|
| 도구 | Alembic 3파일, head `20260602_0002` [출처: 가이드 4절, 코드] | Alembic 하나 | Flyway. 현재 스키마를 기준선으로 |
| 스키마 소스 | 넷: Alembic, `create_all`, 런타임 ALTER, `REQUIRED_*` (C-05) | Alembic 하나. `ENABLE_DB_SCHEMA_BOOTSTRAP=false` | Flyway 하나. 워커는 마이그레이션 안 함 |
| 실행 | 앱 기동 때 | 기동과 분리된 일회성 명령, 배포 전에 | 같다 |
| 검증 | — | 버릴 DB에서 `upgrade → downgrade -1 → upgrade` [출처: 해결 계획 PR-8] | CI가 Flyway 적용 DB로 워커 테스트 [출처: 결정서 4.4] |

- 이 계획에서 새 마이그레이션이 생기는 곳: PR-3b(신고·사용량), PR-4 또는 인프라 전(`ai_reports.slot`과 유일 제약) [제안], PR-10(`read_at`), PR-11(`refresh_tokens`), PR-12(`market_quotes`, `market_news`, `worker_heartbeats`).

### 7.3 로그, 지표, 트레이싱

| | 지금 | PR-12 | 인프라 |
|---|---|---|---|
| 로그 | `logging.basicConfig` 텍스트 [코드: `main.py:43`] | JSON 한 줄, `request_id`·`user_id`·`route`·`status`·`latency_ms` [제안] | Grafana Cloud로 전송 |
| 지표 | 없음 | 하트비트 나이, 발송 적체, 시세 신선도, LLM 토큰·상한 도달 | OTel SDK → Grafana Cloud Free |
| 트레이스 | 없음 | — | OTel. Collector 컨테이너 없이 SDK가 OTLP로 직접 [출처: 결정서 2.12] |
| 인프라 지표 | — | — | CloudWatch 기본 EC2 지표, 상태 검사 알람 |

- OTel을 고른 이유: Python과 Spring 모두 공식 계측이 있어 A에서 B로 가도 대시보드를 그대로 쓴다 [출처: 결정서 2.12].

### 7.4 오류 형식

- 지금 [출처: API 공통 흐름]: 전역 예외 핸들러가 없다. `HTTPException`은 `{"detail": ...}`이고 대부분 문자열이다. 객체를 쓰는 곳이 둘(`/db-check` 503, 댓글 403 `NICKNAME_REQUIRED`)이다. 422는 객체 배열이다. 잡히지 않은 예외는 평문 500이다.
- 프론트: PR-6이 인터셉터 한 곳에서 문장으로 정규화한다.
- 서버 목표 [제안]: `detail`은 유지한다(호환). 잡히지 않은 예외는 `{"detail": "Internal Server Error", "code": "internal_error", "request_id": "..."}` JSON으로 낸다. `request_id`로 로그를 찾는다. 8절 열린 결정 11.
- B로 가면 Spring 기본 오류 형식이 다르다. L4 계약 테스트가 형식을 고정한다.

### 7.5 rate limit

- 지금 없다 (H-04) [출처: API 공통 흐름].
- 챗봇 비용은 DB 일일 상한으로 먼저 막는다(PR-3b). 다중 프로세스에서도 맞다.
- 일반 rate limit은 PR-11. 방식은 8절 열린 결정 9.

### 7.6 백업

- 지금: Supabase Free는 자동 백업이 없다 [출처: 결정서 2.6].
- 목표: 매일 `pg_dump` → S3. 복원 연습 1회를 기록으로 남긴다. "백업은 복원해 봐야 백업이다" [출처: 결정서 2.6].
- RDS로 옮기는 길은 `pg_dump` → RDS 복원 → `DATABASE_URL` 교체 3단계로 열어 둔다 [출처: 결정서 2.6].

### 7.7 로컬 개발 (docker compose)

- 지금: `docker-compose.yml`에 `db`(postgres:15-alpine, `TZ: Asia/Seoul`) 하나 [코드]. 백엔드는 `uvicorn --reload`, 프론트는 `npm run dev`.
- PR-12 목표 [제안]:

```
docker compose up -d db
docker compose run --rm api alembic upgrade head      # 일회성 마이그레이션
docker compose up -d api worker                        # 분리된 두 프로세스
npm run dev                                            # Vite, /api 프록시로 같은 출처
python -m app.jobs.generate_reports --tickers NVDA     # 로컬 생성기 (호스트에서)
```

- 컨테이너 `TZ: Asia/Seoul`과 앱의 naive UTC 규약이 섞이면 R-05 같은 문제가 다시 생긴다. 앱은 항상 `utcnow()`를 쓴다 [출처: 가이드 7.2].
- 버전: CI는 Python 3.13, 결정서의 측정 이미지는 `python:3.12-slim`이다 [코드, 출처: 결정서 2.9]. 이미지를 만들 때 하나로 맞춘다(10절 불일치 12).

---

## 8. 열린 결정

| # | 결정 | 선택지 | 권장 | 언제까지 |
|---|---|---|---|---|
| 1 | 리포트 적재 경로 (결정서 7절 질문 2) | ⓐ 인증된 ingest API ⓑ SSM 포트 포워딩 + 쓰기 전용 DB 역할 | ⓐ. DB 포트를 열지 않고, 스키마 결합을 API 계약이 막고, 노트북에 DB 쓰기 자격 증명을 두지 않는다 [출처: 결정서 2.8] | 인프라 진입 전 |
| 2 | `ai_reports.slot`의 뜻 | ① 생성 날짜(`YYYY-MM-DD`) ② 날짜 + 시간대 묶음(예: `YYYY-MM-DDTHH`, 6시간 단위) ③ 생성기가 정한 실행 id | ② [제안]. 지금 쿨다운이 6시간이라 의미가 같다. ①은 하루 한 번만 허용하고, ③은 재실행을 막지 못한다 | PR-4 |
| 3 | 리포트 실패 기록(R-11) | ① 로컬 실행 기록 파일(JSONL) ② 배포 DB `report_jobs` 테이블 [출처: 해결 계획 5절] | ① 먼저 [제안]. 생성기가 로컬이라 실패도 로컬에서 본다. 배포 DB에 쓰는 표면을 늘리지 않는다 | PR-4 |
| 4 | Toss 정기결제 완성 시점 | ① 인프라 전 ② 인프라 뒤 ③ B로 갈 때 | 사용자 판단. 4-3 순서에 없다. 실제 결제가 필요한지(포트폴리오 데모인지)에 달렸다 | B 결정 지점 |
| 5 | 발송 attempts 상한 | 지금 코드 3 [코드: `notification_service.py:1021`] / 계획 5 [출처: 해결 계획 PR-7] | 5 [제안]. 임대 만료 재집기도 시도로 세므로 3이면 워커 재시작 두 번에 실패가 될 수 있다 [추정] | PR-7 |
| 6 | digest를 in_app에도 남길지 | ① 남긴다(알림함에 보임) ② 외부 채널만(지금) | ① [제안]. 알림함이 생기면 무료 사용자도 요약을 본다 | PR-10 |
| 7 | 새 리포트 알림(`report_enabled`) | ① PR-9에 포함 ② 뺀다 | ① [제안]. 코드가 있고(`_evaluate_report`) 리포트가 핵심 유료 기능이다. 다만 4-3은 "가격·뉴스"만 적었다 | PR-9 |
| 8 | 알림함 API 경로 | ① `/history` 확장 ② 새 `/inbox` | ② [제안]. `/history`는 모든 채널을, 알림함은 in_app만 본다. 뜻이 다르다. ②로 정하면 `/history`는 PR-10이 끝난 뒤 지운다 | PR-10 |
| 9 | rate limit 방식 | ① 프로세스 메모리 토큰 버킷 ② Postgres 카운터 ③ Caddy 플러그인 ④ Redis | ① [제안]. A의 API는 1개 프로세스다. 다중 프로세스가 되면 ②로 간다. 한계를 문서에 적는다 | PR-11 |
| 10 | 챗봇 `usage_date` 시간대 | UTC 날짜 / Asia/Seoul 날짜 | Asia/Seoul [제안]. 사용자가 "오늘"을 KST로 이해한다. 시각 저장은 UTC 규약을 지키고 날짜 계산만 KST | PR-3b |
| 11 | 서버 오류 형식 | ① `detail` 유지 + 500에 `code`·`request_id` ② RFC 9457 problem+json으로 전환 | ① [제안]. 지금 계약을 깨지 않는다. ②는 B로 갈 때 다시 본다 | PR-12 |
| 12 | latest-context `force_refresh` | 승인 #10은 "승인"이지만 무엇을 승인했는지 본문이 없다 [출처: 해결 계획 6절] | PR-12 뒤에는 API가 외부를 부르지 않으므로 `force_refresh`는 의미가 없다. 받되 무시하거나 지운다 [제안]. 승인 내용 확인 필요 [미확인] | PR-5a |
| 13 | PR-8 삭제 목록 정리 | `asset_notification_snapshots`, `/api/notifications/history`를 지울지 | 스냅숏 테이블은 지우지 않는다(PR-9가 쓴다). `/history`는 8번 결정이 날 때까지 두고, ②면 PR-10 뒤에 지운다 [제안] | PR-8 |
| 14 | B로 갈지 (결정서 7절 질문 1) | 예 / 아니오 | 결정서 권장은 "예". 조건은 6.11 | 인프라 종료 뒤 |
| 15 | 무료 플랜 뒤 유료 전환 (결정서 7절 질문 5) | 전환 / 중단 | 5개월차에 정한다. 상한 $20 [출처: 결정서 7절] | 계정 5개월차 |

---

## 9. 용어 설명

| 용어 | 뜻 | 이 프로젝트에서 |
|---|---|---|
| outbox (아웃박스) | 보낼 메시지를 먼저 DB 테이블에 쓰고, 별도 프로세스가 그 테이블을 읽어 보내는 패턴. 비즈니스 데이터와 "보낼 일"을 같은 트랜잭션에 넣을 수 있다 | `notification_events`가 outbox다. 워커가 읽어 Telegram·Gmail로 보낸다 |
| `SELECT … FOR UPDATE SKIP LOCKED` | 행을 잠그며 읽되, 다른 트랜잭션이 이미 잠근 행은 기다리지 않고 건너뛴다. 여러 워커가 같은 대기열에서 서로 다른 행을 집게 해 준다 | PR-7의 발송 1건 집기 |
| 멱등 (idempotency) | 같은 연산을 여러 번 해도 한 번 한 것과 결과가 같은 성질 | 웹훅 `(provider, provider_event_id)`, 리포트 `(asset_id, slot)`, 좋아요 PUT/DELETE |
| 임대 (lease) | "이 행은 내가 2분 동안 처리한다"는 표시. 시간이 지나면 다른 워커가 다시 가져갈 수 있다. 처리 중 죽은 워커 때문에 행이 영원히 묶이지 않게 한다 | `status='sending'` + `next_attempt_at=now+2분` |
| 최소 한 번 (at-least-once) | 메시지가 빠지지는 않지만 드물게 두 번 갈 수 있는 전달 보장 | PR-7 발송의 의미 |
| upsert, `ON CONFLICT` | 있으면 갱신, 없으면 삽입을 한 문장으로. 유일 제약 충돌을 오류 대신 분기로 처리한다 | 즐겨찾기, 좋아요, 챗봇 사용량, 시세 테이블 |
| dedupe key | 같은 사건을 두 번 기록하지 않으려고 만든 키 | `price:{ticker}:{날짜}:{bucket}` 등 |
| 하트비트 (heartbeat) | 프로세스가 주기적으로 "살아 있다"를 기록하는 것 | `worker_heartbeats`, `/health/ready`가 나이를 본다 |
| liveness vs readiness | liveness는 프로세스가 살아 있나, readiness는 일을 받을 준비가 됐나(DB·워커 포함) | `/health`(생존), `/health/ready`(준비) |
| OIDC (OpenID Connect) | OAuth 2.0 위에 "이 사람이 누구인가"를 서명된 ID 토큰으로 알려 주는 표준 | Google 로그인의 ID 토큰. GitHub Actions가 장기 키 없이 AWS 역할을 맡을 때도 OIDC |
| ID 토큰 vs access 토큰 | ID 토큰은 "누구인가"(Google이 발급), access 토큰은 "무엇을 해도 되나"(우리 서버가 발급) | Google ID 토큰으로 신원 확인 → 우리 access JWT 발급 |
| refresh 토큰 회전 | refresh 토큰을 쓸 때마다 새 것으로 바꾸고 옛 것은 폐기 | PR-11 |
| 재사용 탐지 | 이미 바뀐 refresh 토큰이 다시 오면 탈취로 보고 그 사슬(family) 전체를 폐기 | `refresh_tokens.family_id` |
| HttpOnly 쿠키 | JavaScript가 읽을 수 없는 쿠키. XSS로 토큰을 훔치기 어렵게 한다 | refresh 토큰 |
| `Secure`, `SameSite=Lax` | `Secure`는 HTTPS로만 보낸다. `SameSite=Lax`는 다른 사이트에서 시작된 POST에는 쿠키를 붙이지 않는다 | refresh 쿠키 속성 |
| CSRF | 다른 사이트가 사용자 브라우저를 시켜 우리 서버에 요청을 보내는 공격. 쿠키가 자동으로 붙는 인증에서만 문제가 된다 | `/api/auth/refresh`에 `SameSite` + `Origin` 검사 |
| 같은 출처 (same origin) | 스킴·호스트·포트가 모두 같음. 같은 사이트는 그보다 넓다(등록 도메인 기준) | Caddy가 프론트와 `/api`를 한 도메인에서 서빙 |
| entitlement | 구독 등급에서 나온 "할 수 있는 것" 목록 | `can_view_reports`, `can_use_chatbot`, `can_use_notifications` |
| 웹훅 (webhook) | 외부 서비스가 우리 서버로 이벤트를 HTTP로 알려 주는 것 | `POST /api/billing/webhook` |
| HMAC | 비밀 키로 만든 메시지 서명. 본문이 바뀌지 않았고 키를 아는 쪽이 보냈음을 확인한다 | mock 웹훅 `x-payment-signature` |
| IaC (Infrastructure as Code) | 서버·네트워크·권한을 코드로 정의하고 버전 관리하는 것. 같은 환경을 다시 만들 수 있다 | Terraform |
| SSM Session Manager / 포트 포워딩 | AWS 에이전트를 통해 SSH 포트 없이 인스턴스에 접속하거나, 노트북 포트를 인스턴스 안 포트와 잇는 것 | 접속·배포, 적재 경로 ⓑ |
| SSM Parameter Store | AWS의 설정·비밀 저장소. `SecureString`은 암호화해 저장한다 | 운영 시크릿 |
| GHCR | GitHub Container Registry. 컨테이너 이미지 저장소 | 이미지 푸시 대상 |
| readiness 게이트 (리포트) | LLM을 부르기 전에 데이터가 충분한지 `ready`/`limited`/`blocked`로 등급을 매기는 것 | `_grade_report_readiness` |
| 결정적 (deterministic) | 같은 입력이면 항상 같은 출력. LLM 출력은 결정적이지 않다 | `report_facts`는 결정적이어야 근거가 된다 |
| 생존 편향 | 살아남은(성공한) 표본만 보고 판단해 생기는 왜곡 | PR-4 비교 표는 저장 성공 리포트만으로 만든다 |
| 계약 테스트 | 구현을 모른 채 HTTP 요청·응답 모양만 확인하는 테스트 | L4. B 전환 때 두 구현을 같은 테스트로 검증 |
| Testcontainers | 테스트 안에서 실제 DB 컨테이너를 띄우는 라이브러리 | B의 Java 테스트 |
| Alembic / Flyway | Python(SQLAlchemy)과 Java 진영의 DB 마이그레이션 도구 | A는 Alembic, B는 Flyway |
| p95 | 요청 100개를 느린 순으로 세웠을 때 95번째 값. 평균보다 체감 지연에 가깝다 | PR-7 `/health` p95 ≤ 100ms |
| RSS | 프로세스가 실제로 차지한 물리 메모리 | 결정서 3절 측정값 |
| arm64 | ARM 계열 CPU 아키텍처. `t4g` 인스턴스가 이것이다 | 이미지를 arm64로 빌드 |

---

## 10. 문서끼리 다른 곳

코드를 확인할 수 있는 것은 코드를 따랐다.

| # | 내용 | 어느 쪽을 따르나 |
|---|---|---|
| 1 | 해결 계획 머리말은 "리포트는 계속 스케줄러만 만든다"고 적었다. 같은 문서 4-1절은 로컬 생성으로 정했다 | 4-1 (나중 결정) |
| 2 | 해결 계획 4-1은 "배포 DB URL을 환경변수로 넘긴다"를 **결정**으로 적었다. 결정서 2.8은 ingest API를 권하고 7절 질문 2를 보류로 뒀다 | 미정으로 둔다 (3.4절, 8절 1) |
| 3 | 결정서 2.7은 refresh 토큰을 A·B 결정 **뒤**에 한 번만 만들라고 했다. 해결 계획 5절은 C-04를 B(Spring Security)로 뒀다. 해결 계획 4-3은 PR-11로 인프라 **전**에 둔다 | 4-3 (나중 결정). 명세를 언어 중립으로 남긴다 |
| 4 | 해결 계획 PR-7과 7절은 Postgres CI job을 PR-7에서 추가한다고 했다. 4-3은 PR-CI에 Postgres 서비스 컨테이너를 넣었다 | 4-3 |
| 5 | 결정서 5절은 Phase 1 = PR-0..PR-8, Phase 2 = 분리 + 인프라였다. 4-3은 PR-CI·PR-9·PR-10·PR-11을 더하고, 분리(PR-12)와 인프라를 나눴다. 4-3 표에는 PR-8이 없다 | 4-3. PR-8은 PR-12 전에 둔다 (6.9) |
| 6 | 해결 계획 9절 표가 낡았다. N-07이 아직 PR-0에 있고(취소됨), H-02가 PR-8에 있으며(승인 #3으로 PR-3b로 이동), PR-3b 행이 없다 | 본문(PR-0 취소 표시, 4-2절) |
| 7 | 결정서 7절 질문 9는 `/api/notifications/history` 삭제를 권했다. 4-3은 알림함을 만들기로 했다 | 알림함 경로가 정해질 때까지 지우지 않는다 (8절 8·13) |
| 8 | 해결 계획 PR-8은 N-13·C-13 테이블 drop을 후보로 둔다. C-13에는 `asset_notification_snapshots`가 들어간다. PR-9가 쓰는 `evaluate_notifications`가 이 테이블을 읽고 쓴다 [코드: `notification_service.py:794-796`] | 지우지 않는다. 승인 #5도 테이블 drop은 이전 때로 미뤘다 |
| 9 | 해결 계획 PR-3은 챗봇 일일 상한(H-04)을 넣는다. 4-2절은 그 테이블(`chat_usage_daily`)을 PR-3b 마이그레이션에 넣는다. PR-3이 PR-3b보다 먼저다 | 상한 적용을 PR-3b로 옮긴다 [제안] |
| 10 | 발송 attempts 상한: 가이드 2.3과 코드는 3, 해결 계획 PR-7은 5 | 현재 동작은 코드(3). 목표는 8절 5 |
| 11 | 해결 계획 9절은 C-06을 P0 완료로 적었다. 점검 10절은 DGS10 history에서 `"FRED_API_KEY is not set"` 원문 500을 재현하고 C-06으로 표시했다. 코드는 `redact_secrets(str(e))`를 `detail`로 낸다 [코드: `main.py:458`]. 비밀은 가려지지만 비밀이 아닌 내부 메시지는 나간다. P0는 `/db-check` 부분만 고쳤다 | 코드. 남은 부분은 PR-8에서 `/api/market/history` 라우트를 지우면 사라진다(결정서 질문 9) |
| 12 | CI는 Python 3.13 [코드: `backend-tests.yml`], 결정서의 arm64 측정 이미지는 `python:3.12-slim`이다 | 인프라 단계에서 하나로 맞춘다 |
| 13 | 해결 계획 2절은 목표를 "Spring Boot API + Python/LangGraph 배치 워커"로 적어 워커가 리포트를 만드는 것처럼 읽힌다. 결정서 R3과 해결 계획 4-1은 워커가 리포트를 만들지 않고 로컬에서 만든다 | 결정서 R3·4-1 |

### 10.1 해소 (2026-12-20)

위 충돌은 해결 계획 4-4절에서 정리했다. 요약:

- 사용자 결정 4개:
  - 리포트 적재는 ingest API로 한다.
  - refresh 토큰은 PR-11에서 FastAPI로 만든다.
  - 가격 차트를 만들고 `recharts`를 유지한다.
  - 리포트 `metadata`에 출처 이름을 넣는다.
- 정리 9개:
  - 해결 계획 머리말의 "스케줄러만"을 고쳤다.
  - 4-1절의 "DB URL"을 취소했다.
  - PR-8을 PR-12 앞에 넣었다.
  - 챗봇 상한을 PR-3b로 옮겼다.
  - Postgres CI는 PR-CI에서 한다.
  - `/history`와 스냅숏 테이블은 남긴다.
  - attempts 상한은 5로 한다.
  - PR-7에 결과 쓰기 `WHERE` 조건을 넣었다.
  - CI Python 버전을 배포 이미지와 맞춘다.
- 이 문서 6.0의 정형 검증 [추정] 표기는 해소됐다. `.claude/skills/verify-notification-delivery`가 main에 있다(커밋 `b778cbd`). 현재 코드에서 반례 3개를 찾았고, PR-7 설계 모델은 통과한다.
- 8절 열린 결정 1·5·13은 위와 같이 닫혔다.
