# 백엔드 아키텍처 결정 — 2026-12-19

- 목적: 백엔드 구조를 굳히기 전에 이 시스템이 실제로 무엇을 필요로 하는지 정리한다. 그 결과로 구성요소마다 쓸 기술을 정한다.
- 상태: **결정안. 코드는 바꾸지 않았다.** 7절의 질문에 사용자가 답하면 확정된다.
- 입력: [PROJECT_GUIDE.md](PROJECT_GUIDE.md), [API_REFERENCE.md](API_REFERENCE.md), [발견 문제 해결 계획](../harness/records/project/issue-remediation-plan-2026-12-19.md)(4-1·4-2절), [FUNCTION_LEVEL_ANALYSIS.md](FUNCTION_LEVEL_ANALYSIS.md).
- 수치 표기
  - **[측정]**: 이 문서를 쓰며 직접 잰 값이다. 조건을 함께 적는다.
  - **[출처]**: 웹 문서 값이다. URL은 8절에 있다.
  - **[계산]**: 측정·출처 값으로 계산한 값이다.
  - **[추정]**: 근거가 없는 어림이다. 확인 전까지 결정의 근거로 쓰지 않는다.
  - **[판단]**: 점수처럼 작성자의 평가다.

**2026-12-22 개정.** 아래 표의 절은 뒤의 결정으로 바뀌었다. 바뀐 문장 끝에 "2026-12-22 개정"을 달았다. 원래 문장은 지우지 않았다. 리포트와 시세 수집에 대해서는 오른쪽 칸의 결정이 이 문서보다 앞선다. 약칭: 재구축 계획 = [report-pipeline-rebuild-plan-2026-12-22.md](../harness/records/project/report-pipeline-rebuild-plan-2026-12-22.md), 수집 설계 = [pr-daily-collection-design-2026-12-21.md](../harness/records/project/pr-daily-collection-design-2026-12-21.md), 단계 1 설계서 = [stage1-foundation-design-2026-12-22.md](../harness/records/project/stage1-foundation-design-2026-12-22.md), 점검 기록 = [pipeline-editor-sources-review-2026-12-22.md](../harness/records/project/pipeline-editor-sources-review-2026-12-22.md).

| 이 문서의 절 | 바뀐 것 | 바꾼 결정의 자리 |
|---|---|---|
| 1.1 W7, 1.2 R3, 2.3 | 리포트는 서버에서 만든다. 워커(작업 프로세스)가 리포트 생성도 맡는다 | 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절 |
| 1.1 W7, 1.2 R4, 2.8, 2.14, 3.2, 3.4, 4.1, 4.3, 4.4, 5절 Phase 2의 4번과 7번, 7절 질문 2 | 로컬 리포트 생성기, yfinance, 리포트 ingest API를 쓰지 않는다. 리포트의 입력은 공식 출처에서 하루 한 번 받아 저장한 값이다 | 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다) |
| 2.5, 2.6, 2.12, 5절 Phase 2의 2번 | 시세의 표는 `market_quotes`가 아니라 `market_observations`이고, 수집 기록은 `collection_runs`다. `market_news` 대신 발표와 공시를 저장하고 그 표의 이름은 단계 2의 설계서에서 정한다 | 수집 설계 10.6과 11.4의 D1, 재구축 계획 3.2와 5절 |

---

## 0. 결론 먼저

- 목표 구조는 **B = Spring Boot(Java) API + Python 워커 + Postgres 하나**다.
- 실행 순서는 **A가 먼저다.** A(FastAPI API + Python 워커)는 B의 앞부분과 같다. 워커 분리, 배포, IaC, CI/CD, 관측은 두 안에서 그대로 남는다.
- Phase 2가 끝나면 A가 AWS에서 돈다. 그 시점에 B로 갈지 사용자가 다시 정한다(7절 질문 1).
- 배포는 **EC2 `t4g.small`(2 GiB) 한 대 + docker compose**다. Postgres는 같은 인스턴스의 컨테이너로 둔다.
- 지금 문제는 프레임워크가 아니라 구조다. 그래서 프레임워크를 바꾸기 전에 구조부터 나눈다.

---

## 1. 요구사항 도출

### 1.1 워크로드

근거는 PROJECT_GUIDE 1.2·2절, API_REFERENCE "한눈에 보기", 해결 계획 4-1·4-2·5절이다. 트래픽 규모는 운영 지표가 없어서 모두 [추정]이다.

| # | 워크로드 | 지금 위치 | 트래픽 모양 | 일관성 | 지연 | 실패하면 | 비용을 정하는 것 |
|---|---|---|---|---|---|---|---|
| W1 | 읽기 API (시세, 뉴스, latest-context, 리포트, 댓글, 요금제) | FastAPI 라우트, `market_cache` 메모리 읽기 | 사람 요청. 적고 들쭉날쭉하다 [추정] | 최종 일관성으로 충분하다. 시세는 5분 늦어도 된다 | 화면 응답. p95 300ms 안쪽이 목표다 [판단] | 화면이 빈다. 지금은 재시작 직후 `/api/market/prices`가 `{}`다(함정 7.1) | 인스턴스 메모리 |
| W2 | 인증 (Google ID 토큰 검증, 자체 JWT 발급·검증) | `api/auth.py`, `api/deps.py` | 로그인은 드물다. JWT 검증은 인증 요청마다 한다 | 강한 일관성. `google_sub`·`email` 유일성 | 로그인 1회 수 초까지 허용 [판단]. Google 검증이 동기라 루프를 막는다(C-02) | 아무도 로그인하지 못한다 | 비용은 거의 없다. 위험이 크다. 7일짜리 폐기 불가 JWT가 localStorage에 있다(C-04, F-04) |
| W3 | 결제 웹훅 | `POST /api/billing/webhook` | 매우 드물다. 재전송이 온다 | 강한 일관성. 이벤트 1건당 구독 전이 정확히 1회(B-03, B-04) | 결제사 제한 시간 안에 응답한다(Toss 재시도 정책 미확인) | 돈 낸 사용자가 권한을 못 받거나, 안 낸 사용자가 받는다 | 비용 없음. 지금 Toss 정기결제는 501이라 mock만 동작한다(함정 7.6) |
| W4 | 정기 작업 (시세 5분, 뉴스 60분, 다이제스트 cron, 발송 1분) | APScheduler, 웹 프로세스 안 | 시계가 만든다. 일정하다 | 작업마다 동시에 하나만 돌아야 한다. 지금은 프로세스 수만큼 돈다(함정 7.1) | 분 단위면 된다 | 시세가 낡는다. 다이제스트가 중복되거나 빠진다 | 외부 API 쿼터(FMP 하루 180회 등), CPU |
| W5 | 알림 발송 (Telegram, Gmail) | `send_pending_notifications`, 동기 `urlopen` | 다이제스트 시각에 몰린다 | 최소 한 번 발송. 같은 행을 두 번 집지 않는다(N-04) | 분 단위. 환영 메일 최대 1분 지연 승인됨(승인 #11) | 누락이나 중복 발송. 지금은 느린 외부 응답이 서버 전체를 멈춘다(N-03) | 거의 없음 [추정] |
| W6 | 시세 수집과 캐시 | `market_service`, `price_providers` 메모리 dict | W4가 만든다 | 직전 정상값 유지(PR-1). 0이나 빈 값은 저장하지 않는다 | 읽기는 W1과 같다 | 0 고착, 가짜 값 노출(M-02, F-01) | 공급자 쿼터 |
| W7 | 리포트 생성 | 지금은 서버 스케줄러. **결정: 로컬 실행**(4-1절) | 하루 몇 번의 배치 [추정] | `(asset, slot)`당 1건. 재실행해도 같은 결과(R-06) | 상관없다 | 리포트가 낡는다. 게이트가 막으면 저장하지 않는다 | OpenAI 토큰(gpt-4o-mini). 시세 데이터는 yfinance라 0원 (**2026-12-22 개정:** 리포트는 서버의 작업 프로세스에서 만든다. 로컬 실행과 yfinance는 쓰지 않는다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절.) |
| W8 | 챗봇 | `api/chat.py`, PRO만 | 사람 요청. 1회에 LLM 호출 1회 | 일일 상한 30회. 재시작해도 남아야 한다(`chat_usage_daily`, 4-2절) | 수 초 허용 [추정] | 규칙 기반 답으로 내려간다 | OpenAI 토큰. 상한 × PRO 사용자 수로 묶인다 |
| W9 | 커뮤니티 쓰기 (댓글, 좋아요, 신고) | `api/community.py` | 적다 [추정] | 유일성 제약. 경합 시 500이 아니어야 한다(H-01) | 화면 응답 | 500, 하드 삭제(H-02) | 없음 |

### 1.2 워크로드에서 나온 구조 요구

- **R1. 웹 프로세스는 요청만 처리한다.** W4·W5·W6을 웹 밖으로 뺀다. 그래야 API를 재시작하거나 늘려도 작업이 중복되지 않는다.
- **R2. 공유 상태는 DB에 둔다.** 시세 캐시, 발송 대기열, 챗봇 사용량을 프로세스 메모리에 두지 않는다. 쓰는 쪽(워커)과 읽는 쪽(API)이 다른 프로세스가 된다.
- **R3. 배포 서버는 리포트를 만들지 않는다.** 배포된 쪽에 LangGraph와 LLM 키가 없어도 된다. (**2026-12-22 개정:** 리포트는 서버에서 만든다. R3는 뒤집혔다. 근거: 재구축 계획 1절 8번, 점검 기록 0절(R3는 API 호출 한도 때문에 둔 것이었다).)
- **R4. 로컬에서 배포 DB로 쓰는 경로는 하나다.** 인증되고, 멱등이고, 스키마 버전과 맞아야 한다.
- **R5. 외부 호출은 이벤트 루프를 막지 않는다.** 발송과 Google 검증이 대상이다.
- **R6. 인증 토큰은 짧게, 폐기 가능하게 한다.**

### 1.3 비기능 요구

| 항목 | 요구 |
|---|---|
| 운영 인력 | 1명. Claude가 구현하고 PR마다 설명한다. 사용자가 면접에서 설명할 수 있어야 한다 |
| 비용 | 무료 플랜 기간에는 크레딧 안에서 0원에 가깝게. 그 뒤에는 월 $20 안쪽 [판단] |
| 환경 | 로컬 docker, AWS 공개 배포 1개 |
| 엔터프라이즈 우선순위 4개 (같은 비중) | ① 테스트·CI/CD ② 보안·인증 ③ 관측·운영 ④ 인프라·배포 |
| 목표 직무 4개 (같은 비중) | Java/Spring 백엔드, Python 백엔드, AI/LLM 엔지니어, DevOps/클라우드 |
| 기존 근거 | Python 백엔드는 다른 프로젝트에도 근거가 있다. Java는 수업 수준이고 프로젝트 근거가 없다(`wiki/skills/기술-사용-근거.md` 112줄). AWS는 S3 경험만 있고 ECS·RDS·Terraform은 계획 단계다(같은 파일 73·76줄) |

### 1.4 AWS 무료 플랜 (2025-07-15 이후 새 계정) [출처]

| 항목 | 내용 |
|---|---|
| 크레딧 | 가입 시 $100. 기초 서비스를 써 보면 최대 $100를 더 받는다. 합계 최대 $200 |
| 기간 | 가입 후 6개월 또는 크레딧 소진 중 먼저 오는 때까지. 연장할 수 없다 |
| 끝나면 | 유료 플랜으로 올리지 않으면 계정이 정지된다. 90일 안에 올리지 않으면 계정과 데이터가 영구 삭제된다 |
| 크레딧 만료 | FAQ 안에서 6개월과 12개월(유료 전환 후)이 섞여 있다. 콘솔의 Credits 페이지로 확인해야 한다 |
| 무료 대상 EC2 | `t3.micro`, `t3.small`, `t4g.micro`, `t4g.small`, `t8i.micro`, `t8i.small`, `t9g.micro`, `t9g.small`, `c7i-flex.large`, `m7i-flex.large` |
| EC2 "사용 한도" | EC2 문서는 한도를 시간이 아니라 크레딧($100 + 최대 $100)으로 적는다. 즉 무료 대상 인스턴스도 크레딧을 쓴다 [해석] |
| RDS | 무료 플랜에서 `db.t3.micro`, `db.t4g.micro`로 PostgreSQL을 쓸 수 있다. 시간·저장소·백업 한도는 그 페이지에 없다 |
| 제한 | 크레딧을 바로 다 쓰는 일부 서비스는 무료 플랜에서 막힌다. 서비스별 목록은 계정 콘솔에서 봐야 한다 |

인스턴스 사양과 단가:

| 인스턴스 | vCPU | 메모리 | 시간당(온디맨드, Linux) | 월(730시간) |
|---|---|---|---|---|
| `t4g.micro`, `t3.micro` | 2 | 1 GiB [출처] | 미조사 | — |
| `t4g.small` | 2 | 2 GiB [출처] | $0.0168부터 [출처: 제3자, 리전 미표기] | 약 $12.3 [계산] |
| `t3.small` | 2 | 2 GiB [출처] | 미조사 | — |
| `c7i-flex.large` | 2 | 4 GiB [출처] | $0.085 [출처: 제3자, 리전 미표기] | 약 $62 [계산] |
| `m7i-flex.large` | 2 | 8 GiB [출처] | $0.0958 (us-east-1) [출처: 제3자] | 약 $70 [계산] |
| RDS `db.t4g.micro` | 2 | 1 GiB [추정] | $0.016부터 [출처: 제3자] | 약 $11.7 + 저장소 [계산] |

그 밖의 단가 [출처]: 공인 IPv4 $0.005/시간(약 $3.65/월 [계산]). EBS gp3 $0.08/GB-월. EBS 스냅숏 $0.05/GB-월. SSM Parameter Store 표준 파라미터 무료. Secrets Manager $0.40/시크릿-월. Cognito 소셜 로그인 MAU 10,000 무료(OIDC 연동 사용자는 50 MAU). CloudWatch 무료: 로그 5 GB, 사용자 지표 10개, 알람 10개, 대시보드 3개. Grafana Cloud Free: 활성 시계열 10k, 로그 50 GB, 트레이스 50 GB, 보존 14일. Supabase Free: DB 500 MB, 1주 비활성 시 일시정지, 자동 백업 없음. Lightsail 2 GB 번들 $12/월(IPv4 포함).

여기서 나오는 것:
- `c7i-flex.large`·`m7i-flex.large`는 무료 대상이지만 월 $62~70을 크레딧에서 쓴다. $200이 3개월 안에 끝난다 [계산]. 6개월을 버티지 못한다.
- `t4g.small` 한 대는 인스턴스 $12.3 + IPv4 $3.65 + EBS 20 GB $1.6 ≈ **월 $17.5**다 [계산]. 6개월 ≈ $105다. 가입 크레딧 $100만으로는 조금 모자라고, 추가 크레딧을 받으면 남는다.
- RDS를 더하면 월 $29 이상이다 [계산]. 6개월 ≈ $175 이상이라 $200을 거의 다 쓴다.
- 6개월이 지나면 유료 전환은 필수다. 안 하면 데이터가 지워진다. 그 뒤 비용은 위 월액 그대로다.

---

## 2. 결정할 구성요소

### 2.1 점수 기준

- 모든 점수는 1~5이고 [판단]이다. 5가 좋다. 운영비·구현비는 5가 가장 싸다.
- 열: **적합**(요구 R1~R6 적합), **운영비**, **구현비**(1인 기준), **관행**(엔터프라이즈 관행 가치), 그리고 직무 4개의 포트폴리오 신호 **J**(Java/Spring), **P**(Python 백엔드), **AI**(AI/LLM), **D**(DevOps/클라우드).
- 직무 신호는 **이 선택이 더하는 몫**이다. Python 워커와 LangGraph 파이프라인은 모든 안에 들어간다. 그래서 P·AI 신호는 그 위에 더해지는 만큼만 센다.
- 합계는 8개 열의 단순 합(최대 40)이다. 합계가 1~2점 차이면 동점으로 보고 본문 이유로 고른다.

### 2.2 API 프레임워크

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| FastAPI (유지) | 4 | 5 | 5 | 3 | 1 | 3 | 2 | 3 | 26 |
| Spring Boot (Java) | 4 | 3 | 2 | 5 | 5 | 1 | 2 | 3 | 25 |
| Spring Boot (Kotlin) | 4 | 3 | 1 | 4 | 3 | 1 | 2 | 3 | 21 |

- 운영비 근거: FastAPI 앱 RSS 147 MiB, 최소 Spring Boot RSS 285~318 MiB다 [측정, 3절].
- 구현비 근거: FastAPI는 이미 있다. Spring은 엔드포인트 약 38개 재작성과 Java 학습이 든다(4.3절).
- **권장: Spring Boot (Java). 단 Phase 3에서.** 이 표만 보면 동점이다. 갈리는 지점은 직무 커버리지다. A는 Java/Spring 직무 근거를 0으로 둔다. Python 백엔드 근거는 워커와 다른 프로젝트가 이미 준다. 그래서 API 하나를 Java로 두는 것이 네 직무를 고르게 채우는 유일한 방법이다. 위험은 4.4절에 적는다.
- Kotlin은 고르지 않는다. 학습량이 Java보다 크고, Java/Spring 공고에 직접 대응하지 않는다 [판단].

### 2.3 프로세스 분리

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| 모놀리스 (지금) | 1 | 5 | 5 | 2 | 1 | 2 | 1 | 1 | 18 |
| API + 워커 | 5 | 4 | 3 | 5 | 3 | 4 | 3 | 4 | 31 |

- **권장: API + 워커.** R1·R2를 만족하는 유일한 안이다. 지금의 모든 함정(7.1)이 "한 프로세스"에서 나온다.
- 워커는 Python 프로세스 1개다. 시세·뉴스 수집, 다이제스트, 발송을 맡는다. 리포트 생성은 맡지 않는다(R3). (**2026-12-22 개정:** 워커가 리포트 생성도 맡는다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절.)
- A에서는 API와 워커가 같은 Python 패키지·같은 이미지를 쓰고 실행 명령만 다르다. 새 코드가 가장 적다.

### 2.4 작업 스케줄과 대기열

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| APScheduler, 웹 프로세스 안 (지금) | 1 | 5 | 5 | 1 | 1 | 1 | 1 | 1 | 16 |
| 워커 + Postgres 테이블 대기열 (`FOR UPDATE SKIP LOCKED`) | 5 | 5 | 4 | 4 | 2 | 4 | 2 | 3 | 29 |
| Redis 또는 SQS 대기열 | 4 | 3 | 2 | 4 | 3 | 3 | 2 | 4 | 25 |

- **권장: 워커 + Postgres 테이블 대기열.**
  - 정기 실행은 워커 안의 APScheduler가 한다. 워커는 1개라 중복이 없다.
  - 발송 대기열은 `notification_events`를 outbox로 쓴다. PR-7의 `pending → sending → sent/failed`와 임대 방식을 그대로 옮긴다.
  - 큐 시스템을 따로 두지 않는다. 메시지가 분당 수십 건 이하라 [추정] Postgres로 충분하다. 쓰는 쪽과 읽는 쪽이 이미 같은 DB를 본다(Separate Before Serializing Shared State).
- SQS는 로컬 docker에서 흉내 낼 장치가 하나 더 필요하다. Redis는 프로세스와 메모리가 하나 더 든다. 둘 다 지금 규모에서 얻는 것이 없다.

### 2.5 캐시

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| 프로세스 메모리 (지금) | 1 | 5 | 5 | 1 | 1 | 1 | 1 | 1 | 16 |
| Postgres 테이블 (`market_quotes`, `market_news`) | 5 | 5 | 4 | 4 | 2 | 3 | 1 | 2 | 26 (**2026-12-22 개정:** 시세의 표는 `market_observations`이고 수집 기록은 `collection_runs`다. 뉴스 대신 발표와 공시를 저장하고 그 표의 이름은 단계 2의 설계서에서 정한다. 근거: 수집 설계 10.6과 11.4의 D1, 재구축 계획 3.2와 5절.) |
| Redis | 4 | 3 | 3 | 4 | 4 | 3 | 1 | 3 | 25 |

- **권장: Postgres 테이블.** 워커가 쓰고 API가 읽는다. 재시작해도 남아서 기동 직후 `{}` 문제(함정 7.1)가 없어진다. 해결 계획 5절의 B 요구사항과 같다.
- API 쪽 짧은 TTL 메모리 캐시는 측정해서 DB 읽기가 병목일 때만 붙인다. 지금은 붙이지 않는다.
- Redis는 Java/Spring 공고에서 자주 보이는 키워드다 [추정]. 그래도 이 시스템에 필요한 곳이 없다. 필요가 생기면(예: 다중 인스턴스 rate limit) 그때 넣는다.

### 2.6 데이터베이스

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| Supabase Free (지금) | 3 | 5 | 5 | 2 | 1 | 1 | 1 | 1 | 19 |
| RDS PostgreSQL `db.t4g.micro` | 5 | 2 | 4 | 5 | 2 | 2 | 1 | 5 | 26 |
| 같은 EC2의 Postgres 컨테이너 + S3 백업 | 4 | 5 | 3 | 3 | 2 | 2 | 1 | 4 | 24 |

- **권장: 같은 EC2의 Postgres 컨테이너 + 매일 `pg_dump`를 S3로.** 근거는 비용이다. RDS는 월 $11.7 이상을 더해 6개월 크레딧을 거의 다 쓴다(1.4절).
- RDS가 관행 점수는 가장 높다. 그래서 Terraform에서 DB 위치를 한 곳에서 바꿀 수 있게 둔다. 이전은 `pg_dump` → RDS 복원 → `DATABASE_URL` 교체 3단계다. 비용 여유가 생기면 바꾼다.
- Supabase를 떠나는 이유:
  - 자동 백업이 없다 [출처].
  - DB 500 MB 한도가 있다 [출처]. `market_quotes`와 `notification_events`가 쌓인다.
  - 1주 비활성 시 멈춘다 [출처]. 워커가 5분마다 쓰면 멈추지 않을 것이다 [추정].
  - AWS 밖이라 IaC·관측·보안그룹 이야기를 한 곳에서 할 수 없다.
- 백업 복원 연습을 한 번 기록으로 남긴다. 백업은 복원해 봐야 백업이다.

### 2.7 인증

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| Google ID 토큰 + 자체 JWT (지금, 7일, localStorage) | 2 | 5 | 5 | 2 | 1 | 2 | 1 | 1 | 19 |
| Google ID 토큰 + 짧은 access JWT + 회전 refresh 토큰 (프레임워크 무관) | 5 | 5 | 3 | 5 | 3 | 3 | 1 | 2 | 27 |
| 위와 같되 Spring Security(Resource Server)로 구현 | 5 | 5 | 2 | 5 | 5 | 1 | 1 | 2 | 26 |
| Amazon Cognito (Google 연동) | 4 | 4 | 3 | 4 | 2 | 1 | 1 | 4 | 23 |

- **권장: Google ID 토큰으로 신원을 확인하고, 자체 토큰은 access 15분 + refresh 회전으로 바꾼다.** B로 가면 Spring Security로 구현한다.
  - access JWT: 15분 [판단]. 프론트 메모리에만 둔다. localStorage에 두지 않는다.
  - refresh 토큰: 14일 [판단]. `HttpOnly; Secure; SameSite=Lax; Path=/api/auth` 쿠키다.
  - 서버는 `refresh_tokens(id, user_id, family_id, token_hash, expires_at, revoked_at, replaced_by)`에 해시만 저장한다.
  - 쓸 때마다 새 토큰으로 바꾼다. 이미 바뀐 토큰이 다시 오면 그 family를 모두 폐기한다(재사용 탐지).
  - 로그아웃과 "모든 기기에서 로그아웃"은 행 폐기로 한다.
  - `/api/auth/refresh`는 쿠키로 인증하므로 CSRF 방어가 필요하다. `SameSite=Lax`와 `Origin` 검사를 둔다.
- **전제: 프론트와 API가 같은 사이트여야 한다.** 다른 사이트면 `SameSite=None` 쿠키가 되고 브라우저가 막을 수 있다. 그래서 2.9절에서 같은 출처 배포를 권한다.
- Cognito를 고르지 않는 이유: 토큰 발급·폐기의 내부를 직접 설명할 기회가 사라진다. Java·보안 직무에서 그 설명이 신호다. 비용은 문제가 아니다(소셜 로그인 10,000 MAU 무료 [출처]).
- refresh 토큰 작업은 **A·B 결정 뒤에** 한다. A면 FastAPI로, B면 Spring으로 한 번만 만든다.

### 2.8 로컬 리포트 생성이 배포 DB에 쓰는 방법

(**2026-12-22 개정:** 리포트를 서버에서 만들므로 로컬 생성기도 이 적재 경로도 쓰이지 않는다. 근거: 재구축 계획 1절 8번.)

해결 계획 4-1절은 "로컬 실행 시 배포 DB URL을 환경변수로 넘긴다"로 정했다. 이 문서는 그 결정을 바꾸자고 권한다(7절 질문 2).

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| 배포 DB URL 직접 (공개 5432) | 1 | 5 | 5 | 1 | 1 | 1 | 2 | 1 | 17 |
| 배포 DB URL 직접 + SSM 포트 포워딩 + 쓰기 전용 DB 역할 | 3 | 5 | 4 | 3 | 1 | 2 | 2 | 4 | 24 |
| 인증된 ingest API | 5 | 5 | 3 | 5 | 4 | 3 | 3 | 2 | 30 |
| S3에 JSON을 올리고 워커가 적재 | 4 | 5 | 3 | 4 | 1 | 3 | 3 | 4 | 27 |

- **권장: 인증된 ingest API.**
  - `PUT /internal/reports/{ticker}/{slot}`. `(asset_id, slot)` 유일 제약으로 멱등이다. 같은 요청을 다시 보내도 1건이다(Make Operations Idempotent).
  - `GET /internal/reports/{ticker}/latest`. 생성기가 직전 리포트 본문을 읽는 데 쓴다(PROJECT_GUIDE 2.2의 3-3단계).
  - 인증은 기계용 토큰 1개다. 서버는 해시만 들고, 원문은 SSM과 로컬 키체인에 둔다. 회전할 수 있다.
  - 요청 본문은 API 경계에서 검증한다. `quality_status`, `data_as_of`, 길이, 허용 키를 본다.
- 이유:
  - DB 포트를 인터넷에 열지 않는다.
  - 로컬 코드와 배포 스키마 버전이 어긋나도 API 계약이 막는다. 직접 URL이면 로컬 ORM이 배포 스키마와 맞아야 한다(C-05).
  - 노트북에 운영 DB 쓰기 자격 증명을 두지 않는다.
  - DB 위치(컨테이너, RDS)를 바꿔도 생성기는 바뀌지 않는다.
- 두 번째 안은 SSM 포트 포워딩이다. 코드가 가장 적다. 대신 스키마 결합이 남는다.

### 2.9 호스팅

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| EC2 `t4g.small` + docker compose + Caddy | 5 | 4 | 4 | 3 | 2 | 2 | 1 | 4 | 25 |
| Lightsail 2 GB ($12/월) + docker compose | 4 | 4 | 4 | 2 | 2 | 2 | 1 | 2 | 21 |
| ECS on EC2 (`t4g.small` 1대) | 4 | 4 | 2 | 4 | 2 | 2 | 1 | 5 | 24 |
| ECS Fargate + ALB | 4 | 1 | 2 | 5 | 2 | 2 | 1 | 5 | 22 |

- **권장: EC2 `t4g.small` + docker compose + Caddy.**
  - 3절 예산에 B가 들어간다. 월 약 $17.5로 6개월을 버틴다(1.4절).
  - Caddy가 TLS를 맡는다. 프론트 정적 파일도 같은 출처에서 서빙해 CORS를 없앤다(7절 질문 6). 도메인이 하나 필요하다.
  - 22번 포트를 열지 않는다. 접속과 배포는 SSM Session Manager·Run Command로 한다.
- `t4g`는 arm64다. 이미지를 멀티 아키텍처로 빌드한다. `python:3.12-slim`(aarch64)에서 `requirements.txt` 전체가 설치되는 것을 확인했다 [측정].
- Fargate는 vCPU·메모리 시간 요금과 ALB 시간 요금이 더해진다(단가 미조사). 관행 점수는 높지만 이 예산에서 6개월을 넘기기 어렵다 [추정].
- ECS on EC2는 DevOps 신호가 크다. 대신 ECS 에이전트·태스크 정의·서비스 개념을 1인이 함께 운영해야 한다. Phase 2를 compose로 끝낸 뒤 옮길 수 있다. 지금은 고르지 않는다.
- Lightsail은 Terraform·IAM·VPC 이야기가 얕아진다. 무료 플랜 적용 범위도 페이지에 명시가 없다 [출처].

### 2.10 IaC

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| Terraform | 5 | 5 | 3 | 5 | 2 | 2 | 1 | 5 | 28 |
| AWS CDK (TypeScript 또는 Python) | 5 | 5 | 3 | 4 | 2 | 3 | 1 | 4 | 27 |

- **권장: Terraform.** 클라우드 중립이고 공고 빈도가 높다 [추정]. broker-agent 계획도 Terraform이라 두 프로젝트가 같은 도구로 묶인다.
- 상태는 S3 백엔드에 둔다. 잠금 방식(S3 네이티브 잠금 또는 DynamoDB)은 설치할 Terraform 버전 문서로 확인한다 [미확인].
- 관리 대상: 기본 VPC의 퍼블릭 서브넷, 보안그룹(80·443만), EC2와 인스턴스 프로파일, 탄력적 IP, 백업용 S3 버킷, SSM 파라미터 이름(값은 밖에서 넣는다), GitHub OIDC 공급자와 배포 역할, 예산 알림.
- NAT 게이트웨이는 만들지 않는다. 비용이 크다 [추정].

### 2.11 CI/CD

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| GitHub Actions + GHCR + OIDC로 AWS 역할 + SSM Run Command 배포 | 5 | 5 | 3 | 5 | 3 | 3 | 2 | 5 | 31 |
| GitHub Actions + SSH 키로 배포 | 3 | 5 | 4 | 2 | 2 | 2 | 1 | 2 | 21 |

- **권장: 첫째 안.** 장기 AWS 키와 SSH 키를 GitHub에 두지 않는다.
- 파이프라인:
  1. PR: 백엔드 테스트(SQLite + Postgres 서비스 job, PR-7), 프론트 lint·build·Vitest, `terraform plan`. B면 Gradle 테스트 + Testcontainers를 더한다.
  2. main 병합: arm64 이미지 빌드 → GHCR 푸시(태그 = 커밋 SHA).
  3. 배포: OIDC로 역할을 맡고 SSM Run Command로 `docker compose pull && up -d`.
  4. 배포 직후 `/health/ready` 확인. 실패하면 직전 SHA로 되돌린다.
  5. 마이그레이션은 앱 기동과 분리한 일회성 명령으로 먼저 돌린다. `ENABLE_DB_SCHEMA_BOOTSTRAP=false`로 둔다(함정 7.5).

### 2.12 관측

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| CloudWatch만 (에이전트 + Logs + 알람) | 4 | 4 | 3 | 4 | 2 | 2 | 1 | 4 | 24 |
| OpenTelemetry SDK → Grafana Cloud Free (트레이스·지표·로그) + CloudWatch 기본 EC2 지표·알람 | 5 | 5 | 3 | 5 | 4 | 4 | 3 | 5 | 34 |
| 인스턴스에 Prometheus + Grafana + Loki 직접 | 3 | 2 | 2 | 3 | 2 | 2 | 1 | 3 | 18 |

- **권장: 둘째 안.**
  - 앱 원격 측정은 한 곳(Grafana Cloud)으로 모은다. 한도는 시계열 10k, 로그·트레이스 각 50 GB, 보존 14일이다 [출처]. 이 규모에 충분하다 [추정].
  - OTel은 Python과 Spring 모두 공식 계측이 있다. A에서 B로 가도 대시보드와 알림을 그대로 쓴다.
  - Collector 컨테이너는 두지 않는다. SDK가 OTLP로 바로 보낸다. 메모리를 아낀다.
  - CloudWatch는 무료인 EC2 기본 지표와 상태 검사 알람(자동 복구)에만 쓴다.
  - LLM 호출(챗봇)에 토큰 수·지연·상한 도달을 지표로 남긴다. AI/LLM 직무 신호다.
- 운영 신호 3개를 먼저 만든다.
  - 워커 하트비트: 작업마다 `worker_heartbeats`에 마지막 실행 시각을 쓴다. `/health/ready`가 그 나이를 본다.
  - 발송 적체: `pending` 행 수와 가장 오래된 행의 나이.
  - 시세 신선도: `market_quotes`의 최신 `as_of` 나이.
- 셋째 안은 2 GiB 인스턴스 메모리를 크게 쓴다 [추정].

### 2.13 시크릿

| 선택지 | 적합 | 운영비 | 구현비 | 관행 | J | P | AI | D | 합 |
|---|---|---|---|---|---|---|---|---|---|
| SSM Parameter Store `SecureString` (표준) | 5 | 5 | 4 | 4 | 2 | 2 | 1 | 4 | 27 |
| Secrets Manager | 5 | 3 | 4 | 5 | 2 | 2 | 1 | 4 | 26 |

- **권장: SSM Parameter Store.** 표준 파라미터는 무료다 [출처]. Secrets Manager는 시크릿당 월 $0.40이다 [출처]. 이 앱의 시크릿은 15개 안팎이라 [추정] 월 $6 정도가 된다 [계산].
- 자동 회전이 필요한 시크릿(예: RDS 비밀번호)이 생기면 그 하나만 Secrets Manager로 옮긴다.
- 인스턴스 역할이 기동 시 파라미터를 읽어 컨테이너 환경으로 넘긴다. 로컬 docker는 지금처럼 커밋하지 않는 `.env`를 쓴다.

### 2.14 권장 조합 한눈에

| 구성요소 | 권장 |
|---|---|
| API 프레임워크 | Phase 2까지 FastAPI. Phase 3에서 Spring Boot(Java) |
| 프로세스 | API + Python 워커 1개 |
| 스케줄·대기열 | 워커 안 APScheduler + Postgres outbox(`SKIP LOCKED`) |
| 캐시 | Postgres 테이블 |
| DB | 같은 EC2의 Postgres 15 컨테이너 + 매일 S3 백업 |
| 인증 | Google ID 토큰 → access 15분 + 회전 refresh(HttpOnly 쿠키) |
| 리포트 적재 | 인증된 멱등 ingest API |
| 호스팅 | EC2 `t4g.small` + docker compose + Caddy(프론트 같은 출처) |
| IaC | Terraform |
| CI/CD | GitHub Actions + GHCR + OIDC + SSM Run Command |
| 관측 | OTel → Grafana Cloud Free + CloudWatch 기본 지표·알람 |
| 시크릿 | SSM Parameter Store |

---

## 3. 메모리·비용 예산

### 3.1 측정 조건

- 장소: 개발 노트북의 Docker(29.8.0, Linux aarch64 VM, 컨테이너가 보는 메모리 7.7 GiB).
- 횟수: 각 1회. 분산을 재지 않았다. 그래서 수십 MiB 차이는 의미가 없다.
- 부하: 기동 후 가벼운 요청 2,000건(엔드포인트 2개를 번갈아). 실제 트래픽이 아니다.
- RSS는 `/proc/1/status`의 `VmRSS`다. `docker stats` 값은 페이지 캐시를 포함해 더 크다.

### 3.2 구성요소별 메모리

| 구성요소 | 값 | 표기 | 비고 |
|---|---|---|---|
| FastAPI API (현재 `app.main`, 스케줄러·워밍업 끔, Postgres 연결) | RSS 147 MiB | [측정] | `python:3.12-slim`, uvicorn 워커 1개 |
| Spring Boot 4.2.1 최소 앱, JVM 기본 옵션 | RSS 318 MiB | [측정] | web, data-jpa, postgresql, security, oauth2-resource-server, actuator, validation, flyway. `/ping` 1개만 있다 |
| 같은 앱, `-Xmx256m -XX:+UseSerialGC -XX:MaxMetaspaceSize=192m -XX:ReservedCodeCacheSize=64m -XX:TieredStopAtLevel=1 -Xss512k` | RSS 285 MiB | [측정] | 기본 옵션 값은 7.7 GiB 호스트 기준이라 2 GiB에서는 힙 상한이 더 작아진다 |
| 실제 Spring API (엔드포인트 약 38개) | 350~450 MiB | [추정] | 최소 앱보다 빈·클래스가 많다 |
| Python 워커 (시세·알림 모듈 + APScheduler import) | 최대 RSS 60 MiB | [측정] | import만 했다. 수집 중 메모리는 더 크다 |
| Python 워커 실동작 | 100~200 MiB | [추정] | httpx 응답, 시세 dict |
| 리포트 생성기 (`ai_service` + LangGraph import) | 최대 RSS 122 MiB | [측정] | **로컬에서만 돈다.** 서버 예산에 넣지 않는다 (**2026-12-22 개정:** 리포트 생성기는 서버의 작업 프로세스에서 돈다. 그래서 이 줄은 서버 예산에 든다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목.) |
| Caddy 2 | RSS 49 MiB | [측정] | 리버스 프록시만 |
| Postgres 15 컨테이너, 빈 DB, 기동 직후 | 62 MiB | [측정] | `docker stats` 값 |
| Postgres 실사용 | 150~250 MiB | [추정] | `shared_buffers` 기본값 128 MB [출처]가 채워진다 |
| OS + Docker 데몬 + SSM 에이전트 | 250~400 MiB | [추정] | 확인 전 |

### 3.3 합계 (`t4g.small`, 2,048 MiB)

| 구성 | A (FastAPI + 워커) | B (Spring + 워커) |
|---|---|---|
| API | 147~200 | 350~450 |
| 워커 | 100~200 | 100~200 |
| Caddy | 49 | 49 |
| Postgres (인스턴스 안) | 150~250 | 150~250 |
| OS·Docker·에이전트 | 250~400 | 250~400 |
| **합계** | **약 700~1,100 MiB** | **약 900~1,350 MiB** |
| 남는 메모리 | 약 950~1,350 MiB | 약 700~1,150 MiB |

- 단위는 MiB다. 범위 끝은 [추정] 항목에서 나온다. 그래서 합계도 [추정]이다.
- **B도 2 GiB에 들어간다.** 여유는 700 MiB 이상이다 [추정]. 1 GiB 스왑 파일을 안전판으로 둔다.
- 1 GiB 인스턴스(`t4g.micro`, `t3.micro`)에는 B가 들어가지 않는다. A도 Postgres를 같이 두면 여유가 거의 없다 [추정].
- **Postgres는 인스턴스 안에서 돈다.** RDS로 옮기면 위 합계에서 150~250 MiB가 빠지고 월 비용이 $11.7 이상 는다.
- Phase 2가 끝나면 이 표를 `t4g.small` 실기기에서 다시 잰다. 측정 명령과 결과를 기록에 남긴다. 합계가 1,600 MiB를 넘으면 [판단] Postgres를 RDS로 옮기는 안을 다시 연다.

### 3.4 월 비용

| 항목 | 월 | 표기 |
|---|---|---|
| EC2 `t4g.small` | 약 $12.3 | [계산, 단가는 제3자·리전 미표기] |
| 공인 IPv4 1개 | 약 $3.65 | [계산] |
| EBS gp3 20 GB | $1.6 | [계산] |
| S3 백업, SSM, Grafana Cloud Free, GHCR | 거의 0 | [추정] |
| 도메인 | 미조사 | — |
| OpenAI (챗봇 + 로컬 리포트) | 사용량에 비례 | 크레딧 대상 아님 (**2026-12-22 개정:** 리포트는 로컬이 아니라 서버에서 만든다. 근거: 재구축 계획 1절 8번.) |
| **합계 (AWS)** | **약 $17.5** | [계산] |

- 서울 리전 단가는 확인하지 않았다. `terraform apply` 전에 AWS 가격 계산기로 확인한다.
- AWS Budgets 알림을 첫날 만든다. 기준은 월 $20이다 [판단].

---

## 4. 통합안 비교

### 4.1 두 안

- **A = FastAPI API + Python 워커.** 지금 코드를 나눈다.
- **B = Spring Boot API + Python 워커.** A를 만든 뒤 API만 Java로 바꾼다.
- 공통: Postgres 하나, 로컬 리포트 생성기, ingest API, EC2 + compose, Terraform, GitHub Actions, OTel, SSM. (**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).)

### 4.2 직무별로 증명하는 것

| 직무 | A가 증명하는 것 | B가 증명하는 것 |
|---|---|---|
| Java/Spring 백엔드 | 없음 | Spring Security 필터 체인, refresh 회전, JPA·트랜잭션 경계, Flyway, 웹훅 멱등 처리, Testcontainers. 이 직무의 근거가 0에서 생긴다 |
| Python 백엔드 | async FastAPI, 워커, outbox, SQLAlchemy. 다른 프로젝트와 겹친다 | 워커, outbox, SQLAlchemy. API는 빠진다 |
| AI/LLM 엔지니어 | LangGraph 파이프라인, 품질 게이트, 챗봇 상한·그라운딩 | 같은 파이프라인과 게이트. 챗봇을 Java로 옮기면 "다른 언어 서비스에서 LLM 호출·가드"가 더해진다 |
| DevOps/클라우드 | Terraform, OIDC 배포, SSM, OTel, 백업·복원 | 같다. 여기에 두 언어 이미지의 멀티 아키텍처 빌드, JVM 메모리 튜닝이 더해진다 |

### 4.3 이전 작업량

엔드포인트:
- 41개 중 PR-8이 지우는 것은 `POST /api/ai/generate/{ticker}`(C-11) 1개다. 프론트 미사용 라우트 3개(`/api/market/history`, `/api/notifications/history`, `/api/notifications/test`)는 지울지 정하지 않았다.
- B는 약 37~40개를 Java로 옮긴다. ingest API 2개와 refresh·logout 엔드포인트가 더해진다.

테스트: 테스트 함수 236개 [측정: `def test_` 수, 파일별]. pytest 결과 252건은 매개변수 확장을 포함한 수다(해결 계획 7절). 파일별 분류는 [판단]이다.

| 남는 곳 | 파일 (테스트 함수 수) | 합 |
|---|---|---|
| Python에 남는다 (워커·리포트·시세) | `price_providers` 45, `ai_report_quality_gate` 39, `notification_service` 18, `market_warmup_timeout` 11, `macro_service` 7, `ai_report_generation_switch` 4, `log_sanitizer` 4, `graph_tools` 2 | 130 |
| B에서 Java로 다시 쓴다 (API) | `database_config` 13, `p0_security_hotfix` 11, `subscription_api` 10, `notifications_api` 10, `subscription_service` 9, `payment_service` 7, `market_history_route` 5, `report_access_api` 4, `toss_payment_service` 2, `profile_api` 2, `favorites_api` 2, `billing_webhook_api` 2, `auth_deps` 1 | 78 |
| 챗봇 (B에서 Java로 옮길 때만) | `chat_service` 11, `chat_grounding` 8, `chat_llm` 5, `chat_api` 4 | 28 |

- B는 테스트 78~106개(33~45%)를 다시 쓴다 [계산].
- `notification_service` 18개 안에는 API 쪽 이벤트 생성 테스트도 섞여 있다. 정확한 분리는 Phase 3 시작 때 한다.
- **커뮤니티 API 테스트가 0개다.** 프로필·즐겨찾기도 각 2개다. 그래서 A든 B든 **HTTP 계약 테스트 묶음**을 먼저 만든다(Build the Lever).
  - pytest + httpx로 `BASE_URL`에 요청하는 블랙박스 테스트다. 프레임워크 내부를 모른다.
  - A에서는 회귀 방지망이다. B에서는 FastAPI와 Spring이 같은 계약을 지키는지 증명하는 도구다.
- B의 추가 PR 수는 9개 안팎이다 [추정]: 골격·Flyway 기준선·CI, 인증, 프로필·즐겨찾기, 시세·리포트 읽기, 커뮤니티, 결제·웹훅, 알림 설정, 챗봇, 전환과 FastAPI API 삭제.

### 4.4 위험

| 위험 | A | B | 줄이는 방법 |
|---|---|---|---|
| 사용자가 코드를 설명하지 못한다 | 낮음 | **높음.** Java는 수업 수준이다 | PR마다 `wiki/interview/AI-Invest/`에 꼬리질문 자료를 갱신한다(Portfolio CLAUDE.md 6절). 전환 전에 사용자가 필터 체인·트랜잭션·N+1을 직접 설명한다 |
| 두 언어가 한 스키마를 공유한다 | 낮음 | 중간 | 스키마 소유자를 하나로 둔다(B면 Flyway). 워커는 마이그레이션을 하지 않는다. CI가 Flyway 적용 DB로 워커 테스트를 돈다 |
| 메모리 부족 | 낮음 | 중간 | 3.3절 재측정, 스왑, JVM 옵션 |
| 이전이 길어져 두 API가 오래 공존한다 | 없음 | 중간 | 운영에서 두 API를 함께 돌리지 않는다. 브랜치에서 계약 테스트가 모두 통과하면 한 번에 전환하고 같은 물결에 FastAPI API를 지운다(Outcome-Oriented Execution) |
| 무료 플랜 6개월 종료 | 같다 | 같다 | 5개월차에 유료 전환 여부를 정한다(7절 질문 5) |
| yfinance 약관·형식 변경 | 같다 | 같다 | 해결 계획 4-1절 규칙. 원시 시계열을 싣지 않고, 수집 실패는 리포트 차단으로 둔다 (**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).) |

### 4.5 PR-0..PR-8이 남는지

| PR | A | B |
|---|---|---|
| PR-0 코드 삭제 | 남는다 | 남는다. 옮길 코드가 준다 |
| PR-1 시세 정확성 | 남는다 (워커로 간다) | 남는다 (워커로 간다) |
| PR-2 알림·결제·인증 정확성 | 남는다 | 코드는 버려진다. 규칙(B-03 조건부 갱신, B-04, C-03 409, N-10 welcome 예외)과 테스트는 Java 이전의 명세로 남는다. 지금 사용자 피해가 있어서 그래도 한다 |
| PR-3 챗봇·커뮤니티 입력 | 남는다 | 규칙 표와 대표 질문 세트는 남는다. Python 코드는 챗봇을 옮기면 버려진다 |
| PR-3b 신고 컬럼·`chat_usage_daily` | 남는다 | 스키마는 남는다. Alembic 파일은 Flyway 기준선으로 흡수된다 |
| PR-4 리포트 게이트 | 남는다 | 남는다 (리포트 생성기는 Python) |
| PR-5a 출처 표시 | 남는다 | 프론트는 남는다. 백엔드 응답 필드는 Java로 다시 쓴다 |
| PR-5b 품질 배지 | 남는다 | 프론트는 남는다. 챗봇·digest 문구 한 줄은 옮긴다 |
| PR-6 프론트 상태·오류 | 남는다. refresh 도입 때 401 처리만 바꾼다 | 같다 |
| PR-7 발송 동시성·블로킹 | 남는다 | 발송·`SKIP LOCKED`·welcome 이벤트는 워커에 남는다. `ON CONFLICT` 처리(H-01, C-10, H-12)는 API 쪽이라 버려진다 |
| PR-8 승인된 삭제 | 남는다 | 남는다. 옮길 코드가 준다 |

### 4.6 판정

- **B를 목표로 한다.** 이유는 하나다. 네 직무를 같은 비중으로 두면 A는 Java/Spring 칸을 비운다. A의 Python API가 더하는 신호는 워커와 다른 프로젝트가 이미 준다.
- **A를 먼저 끝까지 만든다.** A는 B의 앞부분이라 버려지는 것이 적다. A가 돌아가면 B로 가지 않아도 사이트는 완성 상태다.
- B의 비용은 테스트 78~106개, 엔드포인트 약 38개 재작성과 Java 학습이다. 이 비용을 감당할지는 Phase 2가 끝난 뒤 사용자가 정한다.

---

## 5. 권장 순서

각 Phase는 검증으로 끝난다(Sequence Work into Verifiable Units).

### Phase 0. 계정 준비 (코드 없음)
1. AWS 계정을 만든다. 루트 MFA, 관리자 사용자, 예산 알림 $20을 만든다.
2. 콘솔 Credits 페이지에서 크레딧 만료일을 확인해 기록한다.
3. 검증: 예산 알림 메일 수신 테스트.

### Phase 1. 분리 전 정리 — 해결 계획 PR-0..PR-8
1. PR-0과 PR-8의 코드 삭제를 먼저 한다(Subtract Before You Add).
2. PR-1~PR-7은 계획대로 한다. B로 갈 확률이 높으면 PR-7의 API 쪽 `ON CONFLICT` 묶음은 사용자 피해가 있는 것(H-01 좋아요 500)만 한다.
3. HTTP 계약 테스트 묶음을 만든다. 커뮤니티·프로필·즐겨찾기부터 채운다.
4. 검증: 252 + 새 테스트 통과, 계약 테스트가 로컬 FastAPI에 대해 통과.

### Phase 2. 구조 분리와 배포 — A 완성
1. 워커 진입점 `python -m app.worker`. API는 `ENABLE_SCHEDULER=false`로 고정한다.
2. `market_quotes`·`market_news` 테이블로 메모리 캐시를 바꾼다. 워커가 쓰고 API가 읽는다. (**2026-12-22 개정:** 시세의 표는 `market_observations`이고 수집 기록은 `collection_runs`다. 뉴스 대신 발표와 공시를 저장하고 그 표의 이름은 단계 2의 설계서에서 정한다. 근거: 수집 설계 10.6과 11.4의 D1, 재구축 계획 3.2와 5절.)
3. 알림 outbox를 워커로 옮긴다. `worker_heartbeats`와 `/health/ready`를 만든다.
4. 리포트 생성기 CLI와 ingest API를 만든다. 생성기는 로컬에서만 돈다. (**2026-12-22 개정:** 로컬 리포트 생성기와 yfinance는 쓰지 않는다. 리포트는 서버에서 공식 출처의 저장된 값으로 만든다. 근거: 재구축 계획 1절 3·8·16번, 3.2, 8절 단계 2(수집기 목록에 yfinance가 없다).)
5. 이미지 2개(API, 워커)를 arm64로 빌드한다. 운영 compose에 Caddy와 Postgres를 넣는다.
6. Terraform, GitHub Actions 배포, SSM, OTel, S3 백업을 붙인다.
7. 검증:
   - API를 재시작해도 `/api/market/prices`가 비지 않는다.
   - 워커를 멈추면 `/health/ready`가 실패한다.
   - 같은 리포트를 두 번 ingest해도 1건이다.
   - `t4g.small`에서 3.3절 메모리를 다시 잰다.
   - 백업을 새 DB에 복원해 본다.
   - main 병합 → 배포 → 헬스 확인 → 의도적 실패 시 되돌림을 한 번씩 돌린다.

### 결정 지점: A에서 멈출지, B로 갈지 (7절 질문 1)

### Phase 3a. A에서 멈추면
1. FastAPI에서 refresh 회전(2.7절)을 만든다.
2. 프론트 401 처리를 refresh 흐름으로 바꾼다.

### Phase 3b. B로 가면
1. Spring Boot 골격, Flyway 기준선(현재 스키마를 그대로), Gradle 테스트, Testcontainers, CI job.
2. 인증부터 옮긴다. refresh 회전은 여기서 한 번만 만든다.
3. 도메인별로 옮긴다. 각 PR에서 계약 테스트를 Spring에 대해 돌린다.
4. 계약 테스트가 모두 통과하면 Caddy 대상을 Spring으로 바꾼다. 같은 물결에 FastAPI API 코드를 지운다. 워커는 남는다(Migrate Callers Then Delete Legacy APIs).
5. 검증: 계약 테스트 전체 통과, 브라우저 시나리오(PR-6) 통과, 메모리 재측정.

---

## 6. 가정과 검증 안 된 것

- **Spring 메모리는 최소 앱 값이다.** 실제 38개 엔드포인트 앱은 재지 않았다. 측정은 각 1회다.
- **측정 장소는 노트북 Docker VM이다.** 컨테이너가 7.7 GiB를 봤다. JVM 기본 힙은 호스트 메모리에 비례하므로 2 GiB에서는 값이 다르다.
- **워커 메모리는 import 값이다.** 수집·발송 중 값은 재지 않았다.
- **Postgres 값은 빈 DB, 기동 직후다.**
- **단가는 제3자 사이트의 "부터" 값이고 리전이 명시되지 않았다.** `m7i-flex.large`만 us-east-1로 적혀 있다. 서울 리전 단가는 확인하지 않았다.
- **무료 플랜에서 SSM, CloudWatch, Lightsail, ECS를 쓸 수 있는지 서비스별로 확인하지 않았다.** AWS는 계정 콘솔의 목록을 보라고 한다.
- **크레딧 만료가 6개월인지 12개월인지 문서끼리 다르다.**
- **추가 크레딧 $100은 활동을 해야 받는다.** 받지 못하면 `t4g.small` 6개월 비용($105 [계산])이 가입 크레딧 $100을 조금 넘는다.
- **트래픽 규모를 모른다.** 운영 지표가 없다. 지연 목표 p95 300ms는 [판단]이다.
- **Toss 웹훅 재시도 정책과 제한 시간을 확인하지 않았다.**
- **Supabase가 워커의 잦은 쓰기로 멈추지 않는지 확인하지 않았다.** Supabase를 떠나는 안이라 결정에는 영향이 없다.
- **Terraform S3 상태 잠금 방식은 버전 문서로 확인해야 한다.**
- **Caddy 자동 TLS에는 도메인이 필요하다고 가정했다.** 도메인 비용은 조사하지 않았다.
- **점수표는 모두 [판단]이다.** 측정이 아니다.
- **테스트 분류(Python에 남는 130개, Java로 옮길 78~106개)는 파일 이름 기준 [판단]이다.**

---

## 7. 사용자가 정할 것

| # | 질문 | 권장 |
|---|---|---|
| 1 | Phase 2가 끝나고 A가 AWS에서 돌면, API를 Spring Boot(Java)로 옮기는 Phase 3b로 가겠습니까? | **예.** Java/Spring 직무 근거가 0이다. 단 그 시점에 Phase 2 PR들을 스스로 설명할 수 있는지 먼저 확인한다 |
| 2 | (보류: 사용자가 두 방식의 원리 설명을 요청, 2026-12-19) 4-1절의 "배포 DB URL을 로컬에 넘긴다"를 "인증된 멱등 ingest API"로 바꾸겠습니까? | **결정(2026-12-20): 인증된 멱등 ingest API.** |
| 3 | Postgres를 EC2 안 컨테이너에 두겠습니까, RDS를 쓰겠습니까? | **결정(2026-12-19): EC2 컨테이너 + 매일 S3 백업.** |
| 4 | 리전은 서울(`ap-northeast-2`)로 하겠습니까? | **결정(2026-12-19): 서울 `ap-northeast-2`.** |
| 5 | 무료 플랜 6개월이 끝나면 유료로 전환하겠습니까? 월 상한은 얼마입니까? | **5개월차에 정한다. 상한 $20.** 전환하지 않으면 계정과 데이터가 지워진다 |
| 6 | 프론트를 Vercel에 두겠습니까, 같은 EC2의 Caddy에서 같은 출처로 서빙하겠습니까? | **결정(2026-12-19): 같은 EC2의 Caddy, 도메인 구매.** |
| 7 | B로 가면 챗봇도 Java로 옮기겠습니까? | **예.** LLM 호출 1회와 규칙 표라 크지 않다. 남기면 워커가 HTTP 서비스가 되어 구조가 복잡해진다 |
| 8 | B로 가면 스키마 소유자를 Flyway(Spring)로 바꾸겠습니까? | **예.** 소유자는 하나다. 워커는 마이그레이션을 하지 않는다 |
| 9 | 프론트 미사용 라우트 3개(`/api/market/history`, `/api/notifications/history`, `/api/notifications/test`)를 지우겠습니까? | **2026-12-20 변경: 지우지 않는다.** `/api/market/history`는 가격 차트, `/api/notifications/history`는 알림함이 쓴다. `/test`는 PR-2에서 고친다 |

---

## 8. 출처

- AWS Free Tier FAQ: https://aws.amazon.com/free/free-tier-faqs/
- AWS 무료 플랜 발표(2025-07): https://aws.amazon.com/about-aws/whats-new/2025/07/aws-free-tier-credits-month-free-plan
- AWS 블로그(최대 $200 크레딧): https://aws.amazon.com/blogs/aws/aws-free-tier-update-new-customers-can-get-started-and-explore-aws-with-up-to-200-in-credits
- EC2 무료 대상 인스턴스: https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-free-tier-usage.html
- EC2 범용 인스턴스 사양: https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html
- EC2 컴퓨팅 최적화 인스턴스 사양: https://docs.aws.amazon.com/ec2/latest/instancetypes/co.html
- RDS 무료 플랜: https://aws.amazon.com/rds/free/
- `t4g.small` 단가(제3자): https://instances.vantage.sh/aws/ec2/t4g.small
- `c7i-flex.large` 단가(제3자): https://instances.vantage.sh/aws/ec2/c7i-flex.large
- `m7i-flex.large` 단가(제3자): https://calculator.holori.com/aws/ec2/m7i-flex.large
- RDS `db.t4g.micro` 단가(제3자): https://instances.vantage.sh/aws/rds/db.t4g.micro
- 공인 IPv4 요금: https://aws.amazon.com/vpc/pricing/
- EBS 요금: https://aws.amazon.com/ebs/pricing/
- Lightsail 요금: https://aws.amazon.com/lightsail/pricing/
- SSM Parameter Store 요금: https://aws.amazon.com/systems-manager/pricing/
- Secrets Manager 요금: https://aws.amazon.com/secrets-manager/pricing/
- Cognito 요금: https://aws.amazon.com/cognito/pricing/
- CloudWatch 요금: https://aws.amazon.com/cloudwatch/pricing/
- Grafana Cloud 요금: https://grafana.com/pricing/
- Supabase 요금: https://supabase.com/pricing
- PostgreSQL `shared_buffers` 기본값: https://www.postgresql.org/docs/current/runtime-config-resource.html

## 9. 측정 재현

- Python 의존성: `uv venv -p 3.12` 후 `backend/requirements.txt` 설치. import 최대 RSS는 `/usr/bin/time -l` 또는 `resource.getrusage`.
- 컨테이너: 임시 네트워크에 `postgres:15-alpine`, `caddy:2-alpine`(→ Spring 리버스 프록시), `eclipse-temurin:21-jre`(start.spring.io 최소 앱), `python:3.12-slim`(현재 백엔드, `.env` 없이 더미 환경변수, 스케줄러·워밍업 끔). `curlimages/curl`로 요청 2,000건 뒤 `/proc/1/status`의 `VmRSS`.
- 측정 뒤 컨테이너와 네트워크는 지웠다. 기존 컨테이너는 건드리지 않았다.
