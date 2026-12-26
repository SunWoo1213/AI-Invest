# 개선 로드맵 개정안 (2026-12-21)

- 상태: **독립 검토 완료(2026-12-21). 8절이 본문보다 우선한다.** 2절의 F1·F4·F5·F8·F12, 3.1~3.6, 4절 순서표, 7절의 D1·D5·P1·G1은 8절에서 바뀌었다. 확정 순서는 8.3이다.
- 계기(사용자 지시, 2026-12-21): "분석한 자료를 바탕으로 개선을 어떻게 해 나갈지 계획서를 작성하고 독립 검토한다. 모든 수정은 공식 문서 같은 근거가 있어야 한다. 알맞지 않은 순서나 계획이 있으면 고친다."
- 고치는 대상: `issue-remediation-plan-2026-12-19.md` 4-3절의 단계 순서. PR별 세부(4절)는 건드리지 않는다. 각 PR은 시작할 때 자기 계획서와 독립 검토를 따로 거친다.
- 근거 표기: [코드] 저장소에서 읽음 · [측정] 이 세션에서 실행함 · [조사] 조사 에이전트가 2026-12-21에 원문을 열어 확인함 · [문서] 공식 문서(7절 번호) · [추정] 확인하지 못함.

**2026-12-22 개정.** 아래 표의 절은 뒤의 결정으로 바뀌었다. 바뀐 문장 끝에 "2026-12-22 개정"을 달았다. 원래 문장은 지우지 않았다. 리포트와 시세 수집에 대해서는 오른쪽 칸의 결정이 이 문서보다 앞선다. 약칭: 재구축 계획 = [report-pipeline-rebuild-plan-2026-12-22.md](report-pipeline-rebuild-plan-2026-12-22.md), 수집 설계 = [pr-daily-collection-design-2026-12-21.md](pr-daily-collection-design-2026-12-21.md), 단계 1 설계서 = [stage1-foundation-design-2026-12-22.md](stage1-foundation-design-2026-12-22.md), 점검 기록 = [pipeline-editor-sources-review-2026-12-22.md](pipeline-editor-sources-review-2026-12-22.md).

| 이 문서의 절 | 바뀐 것 | 바꾼 결정의 자리 |
|---|---|---|
| 3.7의 A안, 4절 순서표의 PR-4, 8.3의 PR-4 0단계, 8.6의 5번 | 리포트는 서버의 작업 프로세스가 만든다. 로컬 생성 CLI와 yfinance를 쓰지 않는다. 예전 파이프라인은 고치지 않고 단계 7c에서 지운다. 리포트의 측정은 새 파이프라인으로 단계 5에서 한다 | 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절. 재구축 계획 1절 18번, 8절 단계 5, 6.4 |

## 1. 목적

기존 순서는 2026-12-19~20에 정했다. 그 뒤 네 가지가 새로 나왔다: 하네스 점검에서 드러난 고장, RAG 검토, GraphRAG 근거 조사, 리포트 파이프라인 점검 수단 조사. 이 문서는 그 결과를 순서에 반영하고, 순서가 틀린 곳을 근거와 함께 고친다.

## 2. 새로 확인한 사실

| # | 사실 | 근거 |
|---|---|---|
| F1 | 검증 스킬이 병합 커밋 `2361067`부터 PR 4개 동안 실행되지 않았다. 병렬 브랜치의 의미상 충돌이었고, 브랜치 보호의 `strict`가 꺼져 있어 병합 결과는 검사되지 않았다 | [측정] `pr-harness-plan-2026-12-21.md` 10절, `gh api …/branches/main/protection` → `strict: false` |
| F2 | 설정이 기본으로 저장소 루트 `.env`를 읽는다. 스위치(`AI_INVEST_SKIP_DOTENV`)와 계약 테스트, CI `verify-skill`로 막았다 | [측정] PR #6 |
| F3 | 리포트 파이프라인에 추적이 없다. 토큰·비용을 기록하지 않고, 실패한 생성은 어디에도 남지 않는다(R-11) | [코드] `backend/app`에 callback·usage 기록 없음, 기존 계획 130행·356행 |
| F4 | 리포트 입력은 티커당 뉴스 제목 최대 12건이고 프롬프트에 그대로 들어간다. 뉴스는 메모리에만 있고 매시간 교체된다. 본문은 없다 | [코드] RAG 검토(2026-12-20) |
| F5 | 챗봇은 최신 리포트의 앞 약 450자만 받는다 | [코드] `chat_service.py:518-540` |
| F6 | 거시 분석 단계는 웹 검색 조각에 의존한다. 이미 캐시에 있는 금리·환율이 리포트 입력으로 들어가지 않는다 | [코드] `nodes.py:556-579` |
| F7 | 리포트는 한국어로 쓴다 | [코드] `nodes.py:28` |
| F8 | GraphRAG가 이긴 실험은 60만~500만 토큰 뭉치의 전체 요약·다단계·시간 흐름 질문이다. 5만 6천 토큰 뭉치와 단일 사실 질문에서는 일반 RAG가 앞섰다. 색인 비용은 원문의 약 12배 토큰이다 | [조사] Edge 외 2024, Han 외 2025, Xiang 외 2025 (7절 R1~R3) |
| F9 | 자료가 컨텍스트에 들어가면 통째로 넣는 쪽이 검색보다 정확했다 | [조사] Li 외, EMNLP 2024 (R4) |
| F10 | 전문가가 정리한 인과 지식 그래프는 시장 분석 리포트의 결론 일관성을 올렸다(문서 검색 3.08 → 3.21~3.33, 5점 만점). 그래프는 뉴스 추출이 아니라 분석 리포트에서 만든 것이었다 | [조사] Chen 외, EMNLP 2024 Industry (R5) |
| F11 | LLM 심사 승률은 답의 순서와 길이에 따라 크게 흔들린다 | [조사] Zeng 외 2025, Han 외 2025 (R6, R2) |
| F12 | Langfuse 클라우드 무료(Hobby)는 월 5만 단위, 30일 보관이다. 단위는 추적+단계+점수를 합쳐 센다. LangChain 콜백 핸들러로 붙이고, 짧게 끝나는 작업은 종료 전에 flush해야 한다. 직접 호스팅은 Postgres·ClickHouse·Redis·S3가 필요하다 | [조사] Langfuse 공식 문서 (D1~D4) |

## 3. 기존 순서에서 고치는 것

### 3.1 리포트 실행 기록과 추적을 PR-4 앞으로 (신규 PR-OBS)

- **기존**: 메트릭은 7단계 PR-12에, 실패 사유·비용 기록(R-11)은 "이전할 때 고치는 것"에 있다. PR-4(리포트 게이트)는 그보다 앞이다.
- **문제**: PR-4 계획이 스스로 한계를 적어 두었다. "저장에 성공한 리포트만 있다. 재시도·비용 증가는 이 표로 추정할 수 없다"(130행). PR-4는 게이트를 엄격하게 바꿔 재작성 횟수를 늘릴 수 있는 변경인데, 늘었는지 잴 수단이 없는 순서다. 잰 뒤에 고쳐야 고친 효과를 말할 수 있다.
- **수정**: PR-4 앞에 PR-OBS를 둔다.
  1. `report_runs` 테이블: 생성 시도마다 한 행(성공·실패 모두). 자산, 시작·종료, 결과, 실패 사유, 재작성 횟수, 단계별 토큰·시간 합계. R-11의 "기록" 부분만 당겨 온다. 유니크 제약과 `SKIP LOCKED`는 원래 자리에 둔다.
  2. Langfuse 콜백. 키가 없으면 꺼진다. 테스트와 검증 스킬에서는 항상 꺼진다(`hermetic.py`에 규칙 추가).
  3. 기존 검사 결과(숫자 검사, 정성 주장 검사, 평가자 판정)를 Langfuse 점수로 붙인다.
- **근거**: 기존 계획 130행 [코드]. 콜백 연결, 점수 부착, flush는 D2·D3 [문서]. 토큰 사용량은 LangChain의 `usage_metadata`에서 읽는다 D5 [문서, 동작은 미확인].
- **왜 둘 다인가**: 비용·실패 기록은 운영 데이터라 외부 서비스의 보관 기간(30일)과 무관하게 내 DB에 있어야 한다. 단계별 입출력을 읽는 화면은 만들지 않고 Langfuse를 쓴다.
- **위험**: 무료 한도는 단계 수로 센다. 리포트 1건의 단계 수는 재 보지 않았다 [추정: 60~180]. PR-OBS의 첫 작업으로 1건을 돌려 센다.

### 3.2 관계표는 검색(RAG)이 아니라 리포트 게이트 옆으로 (신규 PR-4b)

- **기존(2026-12-21 내 제안)**: 관계표를 "RAG 평가 세트와 pgvector 비교 뒤"에 둔다고 했다.
- **문제**: 틀린 의존이다. 관계표는 키 조회 한 번이고 검색 기반이 필요 없다. 반대로 PR-4의 3단계가 이미 같은 일을 요구한다. "이미 수집 중인 결정적 거시값(DGS10, 환율 등)을 `report_facts`에 넣는 것을 먼저 한다". 숫자 검사를 엄격하게 하면(R-03) 거시 숫자가 모두 미지원이 되기 때문이다.
- **수정**: PR-4 바로 뒤에 PR-4b를 둔다. 자산·거시 요인 관계표(Postgres 테이블, 수십 행)를 만들고, 연결된 지표의 실제 값을 `report_facts`에 넣는다. 표는 "점검할 경로"만 주고 결론은 실제 값이 정한다.
- **근거**: F6 [코드], F10 [조사], 기존 계획 PR-4 3단계 [코드].
- **효과 측정**: PR-OBS의 `report_runs`(재작성 횟수, 검사 통과)와 PR-4의 `gate_replay` 표로 전후를 비교한다. LLM 심사를 쓰면 답의 순서를 바꿔 두 번 돌린다(F11).
- **위험**: F10의 그래프는 전문가 리포트 6,000건에서 만든 것이다. 수십 행짜리 수작업 표에서 같은 효과가 난다는 근거는 없다 [추정]. 효과가 없으면 넣지 않고 그 결과를 기록한다.

### 3.3 뉴스 저장을 PR-12에서 떼어 앞으로 (PR-12a)

- **기존**: 캐시를 Postgres로 옮기는 일이 7단계 PR-12에 API·워커 분리, 로그와 묶여 있다.
- **문제**: 뉴스가 저장되지 않으면 두 가지가 막힌다. 과거 뉴스 검색(RAG), 그리고 뉴스 알림(PR-9)이 "새 뉴스"를 판정하는 일이다. 뉴스 알림이 메모리 캐시만으로 새 뉴스를 판정할 수 있는지는 확인하지 않았다 [추정]. 프로세스가 재시작하면 캐시가 비므로 중복 알림이 날 수 있다.
- **수정**: PR-12를 둘로 나눈다. PR-12a(뉴스·시세 캐시를 Postgres에 저장)는 PR-9 앞에, PR-12b(API·워커 분리, 구조화 로그)는 원래 자리에 둔다. PR-9의 의존은 검토자가 코드로 확인한다.
- **근거**: F4 [코드].

### 3.4 RAG 순서와 한국어 검색

- **순서**: ① 챗봇에 최신 리포트 전문(PR-3) → ② 평가 세트 → 기준선 검색 → pgvector 비교(PR-12a 뒤) → ③ 주장 단위 근거 확인(그 뒤).
- **①의 근거**: F5, F9. 리포트 1건은 컨텍스트에 들어간다. 검색 없이 푼다.
- **②에서 고치는 것**: 기준선을 "Postgres 전문 검색"이라고만 적었는데, PostgreSQL의 기본 전문 검색 설정에는 한국어가 없다 [문서 P1, 검토자 확인 필요]. `simple` 설정은 공백 단위로만 자르므로 조사가 붙은 한국어 단어를 놓친다. 기준선 후보는 셋이다: `simple` + `pg_trgm`, `pg_bigm`, PGroonga. 어느 것을 쓸지는 평가 세트로 재어 정한다.
- **pgvector**: 수천 행 규모에서는 색인 없이 정확 검색으로 충분하다 [문서 P2]. HNSW 색인은 필요가 측정된 뒤에 만든다.
- **도입 기준**: 벡터 검색이 기준선보다 평가 세트에서 나을 때만 넣는다. 평가 세트는 30~50문항이고 정답 리포트 구간을 함께 적는다. Langfuse 데이터셋·실험에 올린다 [문서 D6].
- **GraphRAG**: 넣지 않는다. 다시 볼 조건은 셋이 모두 충족될 때다. 저장된 뉴스·리포트가 수천 건을 넘고, ②의 평가에서 시간 흐름·자산 간 질문이 실패로 측정되고, 날짜 필터와 관계표로 풀리지 않을 때. 근거: F8.

### 3.5 브랜치 보호: 병합 전 최신 상태 요구

- **문제**: F1. PR의 검사는 PR 브랜치에서 돌았고, 병합된 결과에서는 돌지 않았다.
- **수정**: `main` 보호의 `strict`를 켠다. PR 브랜치가 `main`의 최신 커밋을 포함해야 병합된다 [문서 G1].
- **대가**: 다른 PR이 먼저 병합되면 내 브랜치를 갱신하고 CI를 다시 기다린다. 혼자 한 번에 PR 하나씩 진행하므로 비용이 작다.
- **함께**: `verify-skill`은 5회 연속 통과 뒤 필수 검사로 지정한다(현재 3회).

### 3.6 프론트 테스트 도구를 PR-1 앞으로 (제안)

- **기존**: Vitest는 4단계 PR-6에서 들어온다.
- **문제**: PR-1이 프론트 파일 4곳(`Home.jsx:54`, `CategoryView.jsx:55`, `MarketSnapshot.jsx:92`, `AssetDetail.jsx:289`)의 환율 숨김을 고친다. 이 프로젝트의 버그 수정 규칙은 "실패하는 테스트 먼저"인데, 그때 프론트에는 테스트 러너가 없다.
- **수정 후보**: Vitest 설정만 떼어 PR-1 앞에 둔다(설정, 예시 테스트 1개, CI의 `frontend` 작업에 `npm test`). PR-6의 나머지는 그대로다.
- **대안**: PR-1의 프론트 변경은 검증 스킬의 화면 여정으로만 확인한다. 도구는 늘지 않지만 회귀 테스트가 남지 않는다.
- 어느 쪽이 맞는지 검토 의견을 받는다.

### 3.7 실행 환경이 없는 기간 (사용자 결정 필요)

- **사실**: Render는 정지했고 Vercel 자동 배포는 껐다. AWS 배포는 마지막 단계다. 그동안 스케줄러가 도는 환경이 없으므로 새 리포트가 생기지 않는다.
- **영향**: PR-OBS의 기준선, PR-4b의 전후 비교, Langfuse 추적은 모두 실제 LLM 실행이 있어야 한다.
- **선택지**:
  - A. 로컬에서 통제된 실행. 일회용 Postgres에 스케줄러 작업을 한 번 돌린다(티커 5개). OpenAI 비용이 들고, 키는 사용자가 넣고 실행한다. 순서는 그대로다. (**2026-12-22 개정:** 예전 파이프라인은 고치지 않고 단계 7c에서 지운다. 리포트의 측정은 새 파이프라인으로 단계 5에서 하고 대상은 넷이다. 근거: 재구축 계획 1절 15·18번, 8절 단계 5, 6.4.)
  - B. 최소 AWS 배포를 PR-OBS 앞으로 당긴다. 실제 스케줄로 데이터가 쌓이지만, 인프라를 뒤로 미룬 2026-12-20 결정을 바꾸는 일이다.
- **추천**: A. 결정을 바꾸지 않고 필요한 측정을 얻는다. 비용은 첫 실행에서 잰다.

## 4. 개정된 순서

| 단계 | PR | 내용 | 바뀐 점 |
|---|---|---|---|
| 0 | PR-B, PR-C | 지침 문서 정비, 문제 해결 기록 체계 | 신규(하네스) |
| 0 | 설정 | 브랜치 보호 `strict` 켜기, `verify-skill` 필수 지정 | 신규(3.5) |
| 1 | PR-FE-TEST | Vitest 설정만 | PR-6에서 분리(3.6, 검토 후 확정) |
| 2 | PR-1 | 시세 정확성 | 그대로 |
| 2 | PR-2 | 알림·결제·인증 정확성 | 그대로 |
| 2 | PR-3, PR-3b | 챗봇·커뮤니티. 챗봇에 최신 리포트 전문(RAG ①) | ① 추가 |
| 3 | **PR-OBS** | `report_runs` 기록, Langfuse 추적·점수 | 신규(3.1). PR-12·R-11에서 당김 |
| 3 | PR-4 | 리포트 게이트 + yfinance | 그대로. PR-OBS 뒤 (**2026-12-22 개정:** yfinance는 쓰지 않는다. 예전 파이프라인의 게이트는 고치지 않는다. 근거: 재구축 계획 1절 3·16·18번, 8절 단계 2.) |
| 3 | **PR-4b** | 자산·거시 관계표, 연결 지표를 `report_facts`에 | 신규(3.2) |
| 3 | PR-5a, PR-5b | 출처 표시, 품질 배지 | 그대로 |
| 4 | PR-6 | 프론트 상태·오류, 해지 UI, 차트 | Vitest 설정 제외 |
| 5 | PR-7 | 알림 발송 동시성 | 그대로 |
| 5 | **PR-12a** | 뉴스·시세 캐시를 Postgres에 저장 | PR-12에서 분리(3.3) |
| 5 | PR-9, PR-10 | 가격·뉴스 알림, 알림함 | PR-12a 뒤 |
| 6 | PR-11 | refresh 토큰, rate limit | 그대로 |
| 6.5 | PR-8 | 승인된 삭제·계약 변경 | 그대로 |
| 7 | PR-12b | API·워커 분리, 구조화 로그 | PR-12의 나머지 |
| 8 | **PR-RAG** | 평가 세트 → 기준선(한국어 검색 방식 비교) → pgvector 비교 | 신규(3.4 ②) |
| 8 | PR-RAG-2 | 주장 단위 근거 확인 | 신규(3.4 ③), PR-RAG 결과에 따라 |
| 이후 | 인프라 | AWS, 그 뒤 Spring 여부 | 그대로 |

## 5. 신규 PR의 완료 조건

| PR | 완료 조건 |
|---|---|
| PR-OBS | 실패한 생성도 `report_runs`에 한 행이 남는다(테스트). 키가 없으면 Langfuse 호출이 0건이다(테스트). 리포트 1건의 단계 수·토큰·비용을 재어 기록에 적는다. 검증 스킬 통과 |
| PR-4b | 관계표가 있는 자산의 `report_facts`에 연결 지표 값이 들어간다(테스트). 관계표를 넣기 전후의 재작성 횟수·검사 통과를 같은 입력으로 비교한 표가 기록에 있다. 나빠지면 병합하지 않는다 |
| PR-12a | 재시작 뒤에도 뉴스가 남는다(테스트). 같은 뉴스가 두 번 저장되지 않는다(유니크 제약) |
| PR-RAG | 평가 세트와 채점 스크립트가 저장소에 있다. 검색 방식별 점수표가 기록에 있다. 도입 여부를 표로 정한다 |

## 6. 사용자 결정이 필요한 것

1. 3.7: 실행 환경. A(로컬 통제 실행) 또는 B(배포를 당김).
2. 3.6: Vitest 설정을 앞으로 당길지.
3. PR-OBS의 기준선 실행에 드는 OpenAI 비용. 금액은 첫 실행 전에는 모른다.

## 7. 근거 목록

조사 에이전트가 원문을 연 것은 [조사], 내가 URL만 적고 이 세션에서 열지 않은 것은 [미확인]이다. 독립 검토가 [미확인]을 모두 열어 본다.

| 번호 | 출처 | 쓰인 곳 | 상태 |
|---|---|---|---|
| R1 | Edge 외, "From Local to Global: A Graph RAG Approach to Query-Focused Summarization", https://arxiv.org/abs/2404.16130 | F8 | [조사] |
| R2 | Han 외, "RAG vs. GraphRAG: A Systematic Evaluation and Key Insights", https://arxiv.org/abs/2502.11371 | F8, F11 | [조사] |
| R3 | Xiang 외, "When to use Graphs in RAG" (GraphRAG-Bench), https://arxiv.org/abs/2506.05690 | F8 | [조사] |
| R4 | Li 외, "Retrieval Augmented Generation or Long-Context LLMs?", EMNLP 2024 Industry, https://arxiv.org/abs/2407.16833 | F9 | [조사] |
| R5 | Chen 외, "Knowledge-augmented Financial Market Analysis and Report Generation", EMNLP 2024 Industry, https://aclanthology.org/2024.emnlp-industry.90.pdf | F10 | [조사, PDF 직접] |
| R6 | Zeng 외, "How Significant Are the Real Performance Gains? An Unbiased Evaluation Framework for GraphRAG", https://arxiv.org/abs/2506.06331 | F11 | [조사] |
| D1 | Langfuse 요금, https://langfuse.com/pricing · 과금 단위, https://langfuse.com/docs/administration/billable-units | F12 | [조사] |
| D2 | Langfuse LangChain 연동, https://langfuse.com/integrations/frameworks/langchain | 3.1 | [조사] |
| D3 | Langfuse SDK 개요(flush, 비동기), https://langfuse.com/docs/observability/sdk/overview | 3.1 | [조사] |
| D4 | Langfuse 직접 호스팅 구성, https://langfuse.com/self-hosting | F12 | [조사] |
| D5 | LangChain 콜백 참조(`UsageMetadataCallbackHandler`), https://reference.langchain.com/python/langchain_core/callbacks/ | 3.1 | [조사: 존재만 확인, 동작 미확인] |
| D6 | Langfuse 데이터셋·실험, https://langfuse.com/docs/evaluation/overview | 3.4 | [미확인] |
| P1 | PostgreSQL 전문 검색 설정·사전, https://www.postgresql.org/docs/current/textsearch-configuration.html · https://www.postgresql.org/docs/current/textsearch-dictionaries.html | 3.4 | [미확인] |
| P2 | pgvector README(기본은 정확 검색, 색인은 근사 검색), https://github.com/pgvector/pgvector | 3.4 | [미확인] |
| P3 | pg_trgm, https://www.postgresql.org/docs/current/pgtrgm.html · pg_bigm, https://github.com/pgbigm/pg_bigm · PGroonga, https://pgroonga.github.io/ | 3.4 | [미확인] |
| G1 | GitHub 보호된 브랜치("Require branches to be up to date before merging"), https://docs.github.com/en/repositories/configuring-branches-and-other-features-in-your-repository/managing-protected-branches/about-protected-branches | 3.5 | [미확인] |

## 8. 독립 검토 (2026-12-21)

- 검토자: 초안을 쓴 맥락을 받지 않은 별도 에이전트(`pstack:poteto-agent`, opus high). 코드를 file:line으로 대조하고 7절의 출처를 모두 열었다.
- 결과: 16건(필수 6, 권장 8, 선택 2). 모두 받아들인다.
- 내가 다시 확인한 것 [측정]: `llm.py:8`의 모델 고정, 2026-09-19 측정 기록 두 파일의 숫자, 병합 커밋 `2361067`의 시각(15:39)과 PR #1 병합 시각(16:36), `models.py:320-328`과 `notification_service.py:866-873`, OpenAI 폐기 공지(별도 조회로 원문 행을 확인).

### 8.1 초안이 틀렸던 것

| # | 초안 | 실제 | 반영 |
|---|---|---|---|
| 1 | 모델 교체가 순서에 없다 | **`gpt-4o-mini`가 2027-01-14에 종료된다.** 리포트(`llm.py:8`)와 챗봇 기본값(`config.py:147`)이 이 모델로 고정이다. 공지 원문: "Jan 14, 2027 · gpt-4o-mini, gpt-4o-mini-2024-07-18 · Deprecated · gpt-6-luna · Oct 14, 2026" [문서 O1] | 신규 **PR-MODEL**을 실제 LLM 측정보다 앞에 둔다. 모델을 설정값으로 빼고 대체 모델로 바꾼다. 종료될 모델로 잰 기준선은 비교에 쓸 수 없다. 대체 모델의 단가와 `with_structured_output(method="function_calling")`(`nodes.py:141-142`) 동작은 확인하지 못했다 |
| 2 | "리포트 1건의 단계 수·비용은 재 보지 않았다", "PR-4가 재작성 횟수를 늘리는지 재야 한다" | **이미 두 번 쟀다.** `ai-report/report-generation-measurement-2026-09-19.md`: 20건 중 정상 통과 0, 폴백 5, 거부 15. 20건 모두 재작성 한도 7회를 썼다. 건당 $0.0127, LLM 호출 15.4회, 약 73,000토큰, 83초. 재측정(`report-evaluator-date-context-2026-09-19.md`): 통과 5, 폴백 5, 거부 10, 건당 $0.0120 | 재작성 횟수는 이미 상한에 붙어 있어 "늘었는지"를 잴 수 없다(천장 효과). PR-OBS의 근거를 "결과(통과·폴백·거부) 분포, 건당 비용, 실패 사유의 영속 기록"으로 바꾼다. 비용은 건당 약 $0.012로 추정하고 대체 모델 단가로 다시 계산한다 |
| 3 | 3.3: 뉴스 저장(PR-12a)이 뉴스 알림(PR-9)보다 먼저다 | **전제가 틀렸다.** "이미 본 뉴스"는 이미 Postgres에 있다(`asset_notification_snapshots.last_news_fingerprints`, `dedupe_key`). 재시작 직후에는 중복이 아니라 무발송이 된다. 실제 결함은 스냅숏이 티커 단위로 모든 사용자에게 공유되어, 같은 티커의 두 번째 사용자가 뉴스·리포트 알림을 받지 못한다는 것이다(`models.py:323`, `notification_service.py:871-873, 932-938`) | PR-12a 분리를 취소한다. PR-9의 선행 조건을 "스냅숏을 사용자 단위로 바꾸거나 사용자별 dedupe만으로 판정"으로 적고, 완료 조건에 "같은 티커의 사용자 2명이 모두 알림을 받는다"를 넣는다 |
| 4 | F1·3.5: `strict`가 꺼져서 병합 결과를 검사하지 않았다 | **인과가 틀렸다.** `2361067`은 2026-12-20 15:39의 로컬 병합이고, 첫 PR(#1, CI 도입)은 16:36에 병합됐다. 문제의 병합은 PR도 CI도 거치지 않고 `main`에 직접 올라갔다. `strict`가 켜져 있었어도 막지 못했다. 관리자는 기본으로 보호 규칙을 우회한다 [문서 G1]. 병합 큐는 조직 소유 저장소만 쓸 수 있다 [문서 G2]. 초안의 G1 링크는 404였다 | 대책 셋을 함께 둔다: 관리자 우회 금지(`enforce_admins`)로 직접 push를 막음, `strict` 켜기(병렬 PR의 의미상 충돌 대비), `verify-skill` 필수 지정. `pr-harness-plan` 10.1의 2번 서술도 PR-C의 사례 기록에서 이 인과로 쓴다 |
| 5 | 순서표에서 PR-5b가 PR-6보다 앞 | 기존 계획 38·167행: PR-5b는 PR-4, PR-5a, PR-6 뒤다. 기존 4-3절 표의 오류를 그대로 옮겼다 | PR-5b를 PR-6 뒤로 |
| 6 | 3.1: PR-OBS를 PR-4 앞에 둔다(설계 없음) | 지금 구조로는 실패 행이 사라진다. `generate_daily_reports`가 세션 하나를 쓰고 실패하면 `rollback()`한다(`ai_service.py:978-995`). 또 PR-4 0단계의 CLI 진입점(`app.jobs.generate_reports`)이 아직 없어 PR-OBS가 스케줄러 경로에만 붙는다 | `report_runs`는 별도 세션에서 커밋하고 롤백 경로로 테스트한다. PR-4의 0단계(데이터 provider 인터페이스와 CLI)를 PR-OBS 앞으로 당긴다. 기록은 두 경로가 함께 쓰는 `generate_report_for_ticker` 둘레에 감싼다. 스키마 추가 시 Alembic, `REQUIRED_TABLES`, `check_schema`를 함께 고친다 |

### 8.2 그 밖의 반영

| # | 지적 | 반영 |
|---|---|---|
| 7 | 챗봇에 리포트 전문(RAG ①)을 PR-3에 두면 챗봇 규칙과 부딪힌다. `_summarize_report`는 규칙 기반 답에도 쓰여 전문이 말풍선에 그대로 나간다. 수치 가드가 리포트 속 오래된 가격을 "근거 있음"으로 본다(`chat_grounding.py:194-200`). PR-4 전에는 검증 안 된 저장본을 표시 없이 더 많이 전하게 된다. F5의 "앞 450자"도 부정확하다(다섯 조각을 각 90자) | RAG ①을 PR-5b와 묶어 PR-4 뒤로 옮긴다. 새 필드로 따로 넘기고 규칙 경로는 그대로 둔다. 리포트 숫자는 `data_as_of`와 함께만 허용한다. 리포트 길이 분포를 먼저 잰다 |
| 8 | Langfuse: 공식 문서가 보장하는 끄는 방법은 `LANGFUSE_TRACING_ENABLED`다. 키가 없을 때의 동작은 문서에 없다. SDK는 환경변수를 직접 읽으므로 `hermetic.py`의 Settings 규칙만으로는 막히지 않는다 [문서 D7] | 핸들러는 명시적 플래그와 키가 모두 있을 때만 만든다. conftest와 `env.sh`가 `LANGFUSE_TRACING_ENABLED=false`를 강제한다(`NON_SETTINGS_EXPORTS`에 추가). 짧게 도는 CLI는 끝나기 전 flush한다. trace id는 `report_runs.id`에서 만든다. 아키텍처 결정 2.12(OTel → Grafana)와는 "LLM 추적은 Langfuse, 앱 지표는 OTel"로 나눈다 [문서 D8] |
| 9 | 토큰 사용량: 노드는 구조화 출력의 파싱 결과만 받아 `usage_metadata`가 없다. 공식 방법은 `UsageMetadataCallbackHandler`이고 모델별 합계만 준다 [문서 D5 정정]. 노드별 합계와 하위 그래프 귀속은 확인하지 못했다 | 가짜 모델(`GenericFakeChatModel`)과 콜백으로 프로토타입을 먼저 돌린다. 비용이 들지 않는다 |
| 10 | PR-4b 지표가 기울어 있다. 연결 지표를 `report_facts`에 넣으면 숫자 허용 집합이 커져 품질과 무관하게 통과율이 오른다. "나빠지면 병합하지 않는다"는 표본 수와 기준이 없어 판정할 수 없다 | PR-4b를 따로 두지 않고 **PR-4의 3단계에 넣는다**("어느 자산에 어느 거시값"을 정하는 일이 곧 관계표다). 표는 Postgres 테이블이 아니라 코드 상수로 둔다. 지표는 통과·폴백·거부 비율, 건당 비용, 평가자 판정. 자산당 반복 횟수를 정하고 2026-09-19 기록의 흩어짐(통과본의 재작성 1~7회)을 잡음 수준으로 적는다. 판정 기준값은 사용자 결정이다 |
| 11 | Langfuse 무료 한도: 하루 20건이면 월 600건이고, 건당 60~180단위 [추정]면 월 36,000~108,000단위로 한도 5만을 넘을 수 있다. D1 정정: "30일 보관"이 아니라 "30일 조회 가능, 삭제 아님". 실험이 만든 trace도 단위에 든다 | 로컬 CLI 실행만 추적하거나 공식 샘플링(`LANGFUSE_SAMPLE_RATE`)을 쓴다 [문서 D9]. 건당 단위 수는 PR-OBS에서 잰다 |
| 12 | 한국어 검색: 근거를 바로잡는다. Snowball 사전 목록에 한국어가 없다. 파서의 글자 판정은 DB 로캘(`lc_ctype`)에 달렸다. `simple` 사전은 소문자화와 불용어 처리만 한다(초안의 "공백 단위로만 자른다"는 부정확). pg_trgm은 두 글자 검색어("금리", "환율")에서 순차 탐색이 된다. 지금 이미지(`postgres:15-alpine`)에는 pgvector, pg_bigm, PGroonga가 없다 [문서 P1·P3 정정] | 링크를 `/docs/15/`로 고정한다. 후보를 넷으로 늘린다(`simple`+접두 검색 추가). PR-RAG의 첫 작업은 일회용 컨테이너에서 `ts_debug`와 `show_trgm`을 한국어 문장에 돌려 보는 것이다. 이미지 교체가 선행 작업이다. "수천 행이면 색인 없이 충분"은 출처가 없으므로 [추정]이고 `EXPLAIN ANALYZE`로 잰다 |
| 13 | 3.7 A안: "스케줄러 작업을 한 번 돌린다"는 uvicorn 기동과 시세 공급자 키가 딸려 온다. 2026-09-19 방식(자산마다 별도 프로세스에서 `generate_report_for_ticker`, 임시 DB)이 더 싸고 검증됐다. 빠진 C안: 배선 검증은 가짜 모델로 비용 없이 한다 | A안을 "CLI로 통제 실행"으로 고친다. 배선 검증(실패 행, Langfuse 꺼짐, 콜백 집계)은 가짜 모델로, 실제 LLM은 프롬프트 입력이 바뀌는 비교에만 쓴다 |
| 14 | PR-8의 코드 삭제(H-14·F-17, F-13)는 PR-3·PR-6이 고치는 파일을 건드린다. 기존 계획의 원칙은 "고치기 전에 먼저 지운다" | PR-8을 나눈다. 승인된 코드·파일 삭제(PR-8a)는 PR-3·PR-6 앞으로. 테이블 drop(PR-8b)은 원래 자리 |
| 15 | PR-6의 401 핸들러와 PR-11의 refresh가 같은 인터셉터를 두 번 짠다 | PR-11을 PR-6 바로 뒤로 옮긴다 |
| 16 | Vitest: 설정만 따로 PR로 만들기보다 PR-1에서 등락 표시 로직을 순수 함수로 빼고 node 환경 Vitest로 시험하는 쪽이 싸다. `MarketSnapshot.jsx`는 `pages/`에 있다 | PR-FE-TEST를 취소하고 PR-1에 넣는다 |
| 17 | 출처 없는 숫자와 어긋난 인용 | 평가 세트 30~50문항, 재검토 조건의 "수천 건", 관계표 "수십 행", `verify-skill` 5회는 모두 [판단]이다. F8의 "60만~500만 토큰"은 R6(Zeng)의 수치이고 "약 12배"는 R3의 MS-GraphRAG에만 맞다. F4: Finnhub 뉴스에는 요약이 있다(`price_providers.py:1170-1182`). F10의 점수는 GLM-4가 매긴 것이고 "5점 만점"은 확인하지 못했다 |

### 8.3 확정 순서

| 단계 | PR | 내용 | 초안 대비 |
|---|---|---|---|
| 0 | PR-C | 문제 해결 기록 체계 | 그대로 |
| 0 | 설정 | 브랜치 보호: 관리자 우회 금지, `strict`, `verify-skill` 필수 | 관리자 우회 금지 추가(8.1-4). 사용자 승인 후 |
| 1 | PR-8a | 승인된 코드·파일 삭제 | 앞으로(8.2-14) |
| 2 | PR-1 | 시세 정확성 + Vitest(순수 함수) | Vitest 포함(8.2-16) |
| 2 | PR-2 | 알림·결제·인증 정확성 | 그대로 |
| 2 | PR-3, PR-3b | 챗봇·커뮤니티 | 리포트 전문 제외(8.2-7) |
| 3 | **PR-MODEL** | 리포트·챗봇 모델을 설정값으로, 대체 모델로 교체 | 신규(8.1-1). 2027-01-14 전 |
| 3 | PR-4 0단계 | 데이터 provider 인터페이스와 생성 CLI | PR-4에서 당김(8.1-6) (**2026-12-22 개정:** 로컬 생성 CLI는 만들지 않는다. 리포트는 서버의 작업 프로세스가 만든다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절.) |
| 3 | PR-OBS | `report_runs`(별도 세션), 토큰 콜백, Langfuse | 그대로, 설계 보강 |
| 3 | PR-4 | 리포트 게이트. 3단계에 자산·거시 관계표 | PR-4b 흡수(8.2-10) |
| 3 | PR-5a | 출처 표시 | 그대로 |
| 3 | PR-FORMAT | 일반인 대상 리포트 양식(두 층, 문체 검사). `report-format-research-2026-12-21.md` | 신규. 프롬프트·검사·평가자가 PR-4에서 정리된 뒤 |
| 4 | PR-6 | 프론트 상태·오류 | 그대로 |
| 4 | PR-11 | refresh 토큰, rate limit | PR-6 바로 뒤로(8.2-15) |
| 4 | PR-5b | 품질 배지 + 챗봇에 리포트 전문(RAG ①) | PR-6 뒤로(8.1-5), ① 포함 |
| 5 | PR-7 | 알림 발송 동시성 | 그대로 |
| 5 | PR-9, PR-10 | 가격·뉴스 알림(스냅숏 사용자 단위), 알림함 | 선행 조건 수정(8.1-3) |
| 6 | PR-8b | 테이블 drop 등 계약 변경 | 원래 자리 |
| 7 | PR-12 | API·워커 분리, 캐시·뉴스를 Postgres로, 구조화 로그(OTel) | 분리 취소(8.1-3) |
| 8 | PR-RAG | 이미지 교체 → 한국어 검색 방식 4개 비교 → pgvector 비교 | 그대로, 첫 작업 추가 |
| 이후 | 인프라 | AWS, Spring 여부 | 그대로 |

### 8.4 추가·정정한 근거

| 번호 | 출처 | 쓰인 곳 | 상태 |
|---|---|---|---|
| O1 | OpenAI 폐기 공지 https://developers.openai.com/api/docs/deprecations · 모델 페이지 https://developers.openai.com/api/docs/models/gpt-4o-mini | 8.1-1 | 검토자와 별도 조회가 각각 원문 행을 확인 |
| G1(정정) | GitHub 보호된 브랜치 https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches | 8.1-4 | 검토자 확인 |
| G2 | GitHub 병합 큐 https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue | 8.1-4 | 검토자 확인 |
| D1(정정) | Langfuse 조회 기간과 보관 https://langfuse.com/faq/all/data-access-vs-data-retention | 8.2-11 | 검토자 확인 |
| D5(정정) | LangChain 모델 문서의 Token usage https://docs.langchain.com/oss/python/langchain/models | 8.2-9 | 검토자 확인 |
| D7 | Langfuse Python 레퍼런스(`tracing_enabled`) https://python.reference.langfuse.com/langfuse · flush https://langfuse.com/docs/observability/data-model | 8.2-8 | 검토자 확인 |
| D8 | Langfuse와 기존 OTel 설정 https://langfuse.com/faq/all/existing-otel-setup | 8.2-8 | 검토자 확인 |
| D9 | Langfuse 샘플링 https://langfuse.com/docs/observability/sdk/advanced-features | 8.2-11 | 검토자 확인 |
| P1(정정) | PostgreSQL 15 전문 검색: 사전 https://www.postgresql.org/docs/15/textsearch-dictionaries.html · 파서 https://www.postgresql.org/docs/15/textsearch-parsers.html · 질의 https://www.postgresql.org/docs/15/textsearch-controls.html | 8.2-12 | 검토자 확인 |
| P3(정정) | pg_bigm 비교표 https://github.com/pgbigm/pg_bigm/blob/master/docs/pg_bigm_en.md | 8.2-12 | 검토자 확인 |

### 8.5 확인하지 못한 것

- 대체 모델(`gpt-6-luna`)의 단가와 구조화 출력 호환성.
- 키가 없을 때 Langfuse SDK의 동작. 하위 그래프(`create_react_agent`)에서 노드별 토큰 귀속.
- 리포트 1건의 Langfuse 단위 수. 저장된 리포트의 길이 분포.
- `postgres:15-alpine`에서 한국어 `ts_debug`·`show_trgm` 결과.

### 8.6 사용자 결정 (2026-12-21)

| # | 결정 | 내용 |
|---|---|---|
| 1 | `main` 직접 push | 관리자 우회 금지(`enforce_admins`)는 켜지 않는다. 대신 직접 push는 사용자가 명령할 때만 한다. 평소에는 PR로만 넣는다. `strict`와 `verify-skill` 필수 지정은 켠다 |
| 2 | 대체 모델 | `gpt-6-luna`. 단가와 구조화 출력 호환은 PR-MODEL에서 교체 전에 확인한다 |
| 3 | Stooq 안내 문서 | 삭제한다(`docs/guides/STOOQ_APIKEY_GUIDE.md`) |
| 4 | 리포트 점검 수단 | Langfuse 클라우드 무료 계정 |
| 5 | 실행 환경 | 로컬에서 CLI로 통제 실행(8.2-13). 인프라 순서는 바꾸지 않는다 (**2026-12-22 개정:** 로컬 CLI 실행은 하지 않는다. 리포트는 서버의 작업 프로세스가 만들고, 측정은 재구축 계획 8절 단계 5에서 한다. 근거: 재구축 계획 1절 8번, 8절 "이 순서의 이유"의 마지막 항목. 점검 기록 0절.) |

남은 결정: PR-4의 전후 비교 판정 기준값과 자산당 반복 횟수. 비용에 비례한다(2026-09-19 기록으로 건당 약 $0.012, 대체 모델 단가로 다시 계산). PR-4 계획서에서 정한다.
