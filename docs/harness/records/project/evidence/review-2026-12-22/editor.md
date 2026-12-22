# AI-Invest 리포트 편집장(품질 게이트) 분석과 설계 조사 (2026-12-22)

목표: 편집장을 통과하지 못한 리포트는 절대 나가지 않는다는 결정 아래, 지금 편집장이 좋은 리포트를 통과시키고 나쁜 리포트를 막는지 코드·실행·기록으로 확인하고, 이런 게이트를 어떻게 설계해야 하는지 1차 자료로 정리한다. 재설계안이 아니다. 저장소 파일은 바꾸지 않았다. LLM·공급자 호출 없음.

경로는 `` 기준. 실행 산출물은 이 폴더의 `scripts/demo_gates.py`, `demo_output.json`, `scripts/demo_missing_etf.py`, `demo_missing_etf.txt`.

라벨: (읽음) 코드를 읽음, (실행) 이 조사에서 돌림, (기록) 저장소 기록에서 옮김, (추론) 근거로부터의 추론.

---

## A1. 흐름

```
scheduler → generate_report_for_ticker (ai_service.py:770)
  readiness 검사 (:802-833) ── blocked → ReportReadinessError (저장 안 함)
  graph_app.ainvoke (:873)
    START → financial / news / macro  (각각 DuckDuckGo ReAct 에이전트, LLM)   nodes.py:487-579
          → synthesizer (LLM, StructuredFacts)                                 :582-619
          → bull / bear / risk (결정적, LLM 없음)                              :664-735
          → research_packet (결정적)                                           :835-898
          → writer (LLM)                                                        :901-961
          → [1] 형식 게이트 (결정적)                                            :964-1000
                fail → revision+1 → writer   (revision>=7 → END)              graph.py:45-52
          → [2] 숫자 게이트 (결정적)                                            :1003-1033
                fail → revision+1 → writer   (revision>=7 → END)              graph.py:23-30
          → [3] 정성 주장 게이트 (결정적)                                       :1036-1065
                fail → revision+1 → writer   (revision>=7 → END)              graph.py:33-42
                pass & ENABLE_REPORT_EVALUATOR=false → bypass(is_pass=True) → END
          → [4] LLM 편집장                                                       :1099-1138
                pass → END ; fail → revision+1 → writer (revision>=7 → END)   graph.py:55-60
  is_pass? 예 → AIReport 저장 (:898-931)
           아니오 → 숫자 정제 폴백 (:725-767)
                 조건: format_check_pass=True 이고 fact_check_pass=False
                 숫자를 "(수치 미확인)"으로 치환 → [1][2][3]만 재검사 → 통과면 is_pass=True로 저장
                 ([4] 편집장은 다시 부르지 않는다)
                 아니면 ReportQualityError → 스케줄러가 로그만 남김 (:986-994)
```

- 재작성 한도 `REPORT_MAX_REVISIONS=7` (config.py:142)은 네 게이트가 함께 쓴다.
- LangGraph 1.2.11의 기본 recursion_limit은 10007(`langgraph/_internal/_config.py:32`)이라 7회 루프가 재귀 한도에 걸리지 않는다(실행 확인).
- 모델: writer, synthesizer, 조사 에이전트, 편집장이 모두 같은 `get_llm()` = `REPORT_LLM_MODEL` 기본 `gpt-4o-mini`, temperature 0.2 (graph/llm.py:6-14, config.py:145). 편집장은 `with_structured_output(EvaluationResult, method="function_calling")` (nodes.py:141-142).

### writer가 재작성 때 받는 것 (읽음, 실행)
- 프롬프트 변수: previous_report, structured_facts, research_packet, analysis_framework, bull/bear/risk, feedback, allowed_numbers (nodes.py:945-958). **직전 초안(draft_report)은 받지 않는다.** 매 재작성은 처음부터 다시 쓰는 것이다(temperature 0.2).
- `feedback` 누적 방식이 게이트마다 다르다. 결정적 게이트 셋은 기존 feedback 뒤에 덧붙인다(:985-986, :1018-1019, :1050-1051). 편집장은 덮어쓴다(:1136). 그래서 (실행, `demo_output.json` FEEDBACK)
  - 1회차 형식 실패 → 2회차 형식 통과 후 숫자 실패: feedback에 이미 고친 형식 지적이 남아 있다(`after_round2_fact_fail_contains_stale_format_msg: true`).
  - 편집장 실패 뒤: 그 전의 결정적 지적은 모두 사라지고 편집장 문장 하나만 남는다(`deterministic_history_lost: true`).

## A2. 게이트별 표

| 게이트 | 검사하는 것 | 받는 증거 | 볼 수 없는 것 | 잘못 막는 예 | 잘못 통과시키는 예 |
|---|---|---|---|---|---|
| [1] 형식 (결정적) | 10개 고정 제목이 `#` 제목으로 정확히 있나(정규화 후 완전 일치, :369-376). 8번 섹션 안에 자산군 주제 5개의 라벨이 글자 그대로 있고, 그 뒤 12자 이상 + 숫자 또는 18개 단어(데이터, 확인, 리스크…) 중 하나(:398-426) | 초안, `report_facts.analysis_framework` | 내용의 참·거짓, 독자에게 쓸모 | (실행) `## 1. 핵심 요약 (Executive Summary)` → "핵심 요약 없음". `실적·마진·가이던스` → 주제 없음(쉼표·슬래시는 정규화에서 안 지워짐, :334). 주제를 `###` 소제목으로 쓰면 8번 섹션이 거기서 끊겨 **주제 5개 모두 없음**(FR5) | (실행) `- 계절성: 이 부분은 리스크가 있을 수 있어 확인이 필요합니다.` 같은 빈말 다섯 줄이 통과(FA5) |
| [2] 숫자 (결정적) | 본문의 모든 숫자 토큰이 다섯 묶음(report_facts, structured_facts, financial/news/macro_facts) 어딘가의 숫자와 절댓값으로 같은가. 0~10 정수, 올해±1, 날짜·시각은 항상 허용(:199-267) | 초안, 다섯 묶음 | 숫자의 의미(어느 지표의 값인지), 방향, 단위, 출처·기준 시각. **허용 목록의 일부는 LLM synthesizer가 웹 검색 결과로 만든 structured_facts에서 온다** — 근거 자체가 모델 출력이다(:591-604) | (실행) 사실 187.4321 → `187.43달러` 거부(FR1). 사실에서 계산한 `6.96달러`, 지수 이름 `S&P 500`의 500 거부(FR2) | (실행) `지금 매수를 추천합니다. 2027년 목표가는 2026달러이며 최소 10% 상승이 확실합니다.` 통과(FA1: 2026은 연도, 10은 0~10). 사실 -3.62%인데 `3.62% 상승` 통과(FA2, 절댓값 비교 :177-196) |
| [3] 정성 주장 (결정적) | 6개 규칙의 trigger 구절이 문장에 있으면, 그 규칙의 evidence 단어 하나가 **증거 텍스트 전체 어디든** 있는가(:471-484) | 초안, report_facts 일부, structured_facts 여러 키, provider facts, bull/bear/risk (:429-468) | 주장과 증거의 대응. 규칙 6개 밖의 모든 주장(지어낸 사건, 목표가, 권유) | (실행) 뉴스 `Fed cuts rates by a quarter point`가 있는데 `연준 정책이 완화적으로 전환되었습니다.` 거부(FR4: evidence 단어가 한국어·FOMC·CPI뿐). 형식 게이트가 요구하는 주제 라벨 `ETF와 규제 뉴스`, `연준 정책`, `온체인 또는 거래소 데이터 한계` 자체가 trigger에 걸린다 | (실행) "데이터가 없다"는 한계 문장이 증거가 된다. KR: 한계 `재무제표와 가이던스는 … 수집 범위 밖` 때문에 `가이던스 상향으로 실적 개선` 통과(FA3). BTC: `온체인/거래소 데이터는 … 사용하지 않습니다` 때문에 `거래소 유출이 급증` 통과(FA4). BTC에서 ETF 뉴스가 **없을 때** 누락 표시 `regulatory_or_etf_news`가 "etf" 증거가 되어 ETF 규칙이 통과, 있을 때보다 느슨하다(`demo_missing_etf.txt`) |
| [4] LLM 편집장 | 5기준: 최신성, structured_facts와 모순, 한국어 품질, 알려진 한계 표기, 근거 없는 숫자/주장. "하나라도 미흡하면 FAIL" (:1104-1119) | 오늘 날짜, data_as_of, 알려진 한계 목록, 초안, structured_facts (:1081-1127). 프롬프트 약 1,300자 + 초안 (실행) | report_facts(뉴스 제목·URL·as_of 원본), provider facts, research_packet, analysis_framework, previous_report, 직전 판정. 숫자 게이트가 인정하는 다섯 묶음 중 넷 | (기록) 2026-09-19 1차 측정: 51번 호출, PASS 0. 날짜를 몰라 "현재 시점이 2023년"이라고 판단. 2차: 거부 6건 중 5건이 writer 예시 문구 "6시간 전"을 모호하다고 지적 | (추론) 판정 기준표가 없고, 같은 모델이 쓰고 평가한다. 목표가·권유 표현은 5기준에 없다. 폴백 경로는 편집장을 아예 거치지 않는다(아래) |
| 폴백 (결정적) | [1][2][3] 재검사 | 위와 같음 | 편집장 판정 | — | (실행) `지금 매수를 추천합니다. 목표가는 (수치 미확인)달러, P/E는 (수치 미확인)배입니다.`가 `is_pass=True`로 저장됨. 기존 테스트도 `P/E는 (수치 미확인)배`를 `quality_status == "pass"`로 기대한다(tests/test_ai_report_quality_gate.py:1009-1063). (기록) 1차 측정에서 저장된 5건 모두 이 경로였다 |

## A3. 프롬프트와 게이트의 모순, 채울 수 없는 요구

1. **Delta 문장**: writer는 이전 리포트가 있으면 "무엇이 달라졌는지(Delta)"를 서론 맨 앞에 "강렬하게", 예시 "6시간 전과 비교하여 …"(nodes.py:907-909). 편집장은 이 표현을 모호하다고 거부(기록, 2차 측정 6건 중 5건). 편집장은 previous_report를 받지 않아 Delta가 맞는지 확인할 수도 없다(:1121-1127). research_packet의 `prior_report_delta`는 항상 비어 있고 "not yet deterministic"(:890-895)인데 writer에게는 "research_packet is the controlling packet. Do not invent analysis outside its entries"(:928). 한 프롬프트 안에서 "Delta를 강렬하게 써라"와 "packet 밖 분석을 만들지 마라"가 부딪친다.
2. **근거 범위가 게이트마다 다르다**: 숫자 게이트는 다섯 묶음을 인정(:228-236), writer 허용 목록도 다섯 묶음(:291-330), 편집장은 structured_facts만 본다. FMP 시가총액·베타처럼 provider facts에만 있는 숫자는 [2]를 통과하고 [4]의 5번 기준에 걸릴 수 있다(추론).
3. **"~만을 기반으로"가 두 번**: "structured_facts, analysis_framework, bull_thesis, bear_thesis, risk_review, feedback만을 기반으로"(:911)와 "research_packet is the controlling packet"(:928). 여기에 previous_report까지 준다.
4. **채울 자료가 없는 필수 주제**: report_facts의 `valuation`, `financials`, `macro`, `risks`는 늘 빈 목록(ai_service.py:596-601). 그런데 STOCK_US는 "밸류에이션과 시가총액", "실적, 마진, 가이던스", COMMODITY는 "계절성", BOND_US는 "수익률 곡선", "CPI와 실질금리"를 8번 섹션에서 "라벨만 나열하지 말고" 써야 한다(nodes.py:915-918, ai_service.py:116-212). 결과는 둘 중 하나다. 한계 문장으로 채워 [1]을 통과하거나(빈말도 통과, FA5), 웹 검색에서 숫자를 가져온다(기록: XAU 캡처의 "4600, 4800, 5000, 5400 강세 목표가", report-format-and-inputs-research-2026-12-22.md:90).
5. **주제 라벨과 정성 게이트의 충돌**: CRYPTO 주제 "ETF와 규제 뉴스", BOND_US "연준 정책"은 형식 게이트가 글자 그대로 요구하는데, 그 라벨 문자열이 정성 게이트 trigger("규제 뉴스", "연준 정책")에 걸린다(실행 FR4·FA4). 통과 여부는 증거 텍스트에 우연히 "금리"나 "정책"이 있는지에 달려 있다. (기록) DGS10은 정성 게이트에서 6회 실패 뒤 숫자 게이트로 끝나는 패턴이 3건.
6. **Bear 시나리오가 "데이터 없음"으로 채워진다**: bear_factors가 비면 `risks`, `data_limitations`로 채운다(nodes.py:692-696). 자산을 조심할 이유가 아니다. 어떤 게이트도 보지 않는다.
7. **언어**: "불가피한 기술 용어/티커 외 영어 금지"(:26-30)인데 고정 제목이 "Bull 시나리오", "Bear 시나리오"(:913). 편집장 3번 "한국어 품질"이 이것을 어떻게 볼지는 정해져 있지 않다.

## A4. 항상 통과하거나 항상 막는 기준, 반증할 수 없는 기준

- 형식 게이트의 "실질 논의" 판정은 주제 라벨 뒤에 12자와 "확인"·"리스크" 같은 흔한 단어만 있으면 참이다. 라벨이 있으면 사실상 떨어지지 않는다(실행 FA5).
- 정성 게이트는 증거 텍스트 전체에서 단어 하나를 찾는다. 증거 텍스트에는 한계 문장과 누락 표시가 들어 있어(:449-451, risk_officer :717-723), 데이터가 **없다**는 사실이 주장을 뒷받침한다(실행 FA3, FA4, ETF 사례).
- 편집장은 9월 1차 측정에서 항상 막는 게이트였다(0/51). 날짜를 넣은 뒤 5/47(기록).
- 편집장 3번 "한국어 품질"은 기준표가 없다. 1번 "오래된 정보를 현재처럼 쓰지 않았는가"는 뉴스별 as_of를 받지 못해 판단할 근거가 없다(structured_facts에 남아 있을 때만).
- 빠진 검사: 매수·매도·목표가·"확실" 같은 권유 표현(writer 프롬프트 한 줄 :920뿐, 실행 FA1), 숫자마다 출처와 기준 시각, 6개 규칙 밖의 지어낸 사건, 오래된 뉴스(이벤트는 지난 30일 실적 일정인데 "핵심 촉매"로 쓰인다, report-format-and-inputs-research-2026-12-22.md:70), 과장된 어조(writer에게 "강렬하게"라고 시킨다), 분량, 일반인 독자에게 읽히는지, 양쪽 논거의 균형. 독자에게 쓸모 있는지를 보는 기준은 하나도 없다.

## A5. 측정되는 것과 안 되는 것

- 정답 자료: **없다.** 사람이 판정한 리포트 표본, 편집장 판정이 옳았는지의 라벨, eval 세트가 저장소에 없다(`git ls-files`에서 eval/golden/label 검색: 편집장 관련 기록 문서 3개뿐). 기록도 이를 인정한다: "편집장의 거부가 옳았는지(사람이 판정한 표본이 없다)"(report-format-and-inputs-research-2026-12-22.md:384).
- 테스트: `tests/test_ai_report_quality_gate.py` 등 45개 통과(실행, 0.98초). 이 테스트들은 게이트가 코드대로 움직이는지(라우팅, 정규화)를 본다. 게이트 판정이 옳은지는 보지 않는다. 편집장 테스트는 프롬프트에 날짜가 들어가는지만 본다(:791).
- 거부될 때 남는 것: 스케줄러 `logger.error`에 `revision_count`와 마지막 `feedback` 문자열(ai_service.py:986-994). 각 게이트 노드의 info 로그(실패 사유, revision 번호). **초안 본문, 회차별 판정 이력, 편집장의 회차별 피드백은 저장되지 않는다.** metadata는 예외 객체에만 있고 DB에 들어가지 않는다(rollback).
- 저장될 때 남는 것: quality_status, quality_feedback(누적된 지난 실패 문구 포함), 게이트 통과 bool 3개, revision_count, metadata_json의 fallback_sanitized. API는 metadata를 비워서 내보내므로 독자는 폴백 저장본을 구별할 수 없다(기록, main.py:475-480).
- 리포트 점검 도구(Langfuse)는 앱 코드에 연결되어 있지 않다(`backend/app` grep 결과 없음).
- 측정된 숫자(기록, 2026-09-19, gpt-4o-mini, 5자산×4회): 1차 통과 0·폴백 5·거부 15, 2차 통과 5·폴백 5·거부 10. 건당 약 $0.012, LLM 호출 14~15회. 표본 20건.

---

## B. 설계 규칙 (2026-12-22에 가져온 자료)

| # | 규칙 | 출처와 인용 | 지금 편집장 |
|---|---|---|---|
| 1 | 판정할 수 있는 것은 코드로 먼저, 모델은 코드가 못 하는 것만 | Anthropic, Develop tests: "choose the fastest, most reliable, most scalable method: 1. Code-based grading: Fastest and most reliable … 3. LLM-based grading: … Test to ensure reliability first, then scale." https://platform.claude.com/docs/en/test-and-evaluate/develop-tests · OpenAI graders: "Use an LLM‑as‑a-judge when code falls short." https://developers.openai.com/api/docs/guides/graders · Hamel Husain: "You might not even need a LLM judge for some errors" https://hamel.dev/blog/posts/llm-judge/ | **일부 따름.** 결정적 게이트가 먼저 돈다. 그러나 코드로 잡을 수 있는 권유 표현·목표가·숫자의 방향·출처 표기는 어느 쪽에도 없다 |
| 2 | 모델 판정은 사람 라벨과 맞춰 본 뒤에 쓴다 | Anthropic 위와 같음 "Test to ensure reliability first, then scale." · OpenAI eval best practices: "Use human feedback to calibrate automated scoring." 반대 사례로 "Not calibrating your automated metrics against human evals." https://developers.openai.com/api/docs/guides/evaluation-best-practices · Vertex: "prepare an evaluation dataset with human ratings as the ground truth", 지표는 "2-class balanced accuracy", "2-class balanced f1 score", confusion matrix https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/evaluate-judge-model · Hamel: "Treat the human labels as ground truth." | **따르지 않음.** 라벨 표본 0건 |
| 3 | 일치는 원시 일치율이 아니라 클래스별로 잰다 | Hamel: "Raw agreement can be misleading when classes are imbalanced." TPR·TNR로 잰다 · Eugene Yan: Cohen's kappa "provides a more precise and conservative measurement of alignment compared to percentage agreement" https://eugeneyan.com/writing/llm-evaluators/ | **측정 없음.** 잘못 막기(=좋은 리포트 거부)와 잘못 통과를 따로 셀 수 없다 |
| 4 | 이진 통과/실패 + 이유 | Hamel: "No complex scoring scales or multiple metrics. Just a clear pass or fail decision." 이유(critique)는 "detailed enough so that you can use it in a few-shot prompt" · Eugene Yan: "Where possible, I have my evaluators return binary outputs." · OpenAI: "Use pairwise comparison or pass/fail for more reliability" | **따름(형식만).** `is_pass` + `feedback`. 단 기준 5개를 하나의 bool로 합쳐 어느 기준에서 떨어졌는지 구조로 남지 않는다 |
| 5 | 기준은 구체적으로, 기준마다 따로 | Anthropic, Define success: "Specific: … Instead of “good performance,” specify …" https://platform.claude.com/docs/en/test-and-evaluate/define-success · Anthropic: "Have detailed, clear rubrics", "might require several rubrics" · Eugene Yan: "specific criteria had the highest agreement and correlation with human annotators while general criteria had the lowest." | **따르지 않음.** "한국어 품질", "최신성"에 기준표가 없다. 5기준이 한 호출·한 bool |
| 6 | 판정 전에 추론 | Anthropic: "Encourage reasoning: … reasons before it produces an evaluation score." · OpenAI: "reasoning before scoring improves eval performance" | **따르지 않음(추론).** 스키마 필드 순서가 `is_pass` 다음 `feedback`(nodes.py:55-57)이라 function calling 인자가 판정을 먼저 쓰고 이유를 뒤에 쓴다. 확인되지 않음: 모델이 필드 순서를 지키는지 |
| 7 | 쓴 모델과 다른 모델로 평가 | Anthropic Develop tests 예제 주석: "Generally best practice to evaluate with a different model from the one used to generate the evaluated output" · Panickssery 외 2024: "self-preference, where an LLM evaluator scores its own outputs higher than others'" https://arxiv.org/abs/2404.13076 · Zheng 외 2023: "position, verbosity, and self-enhancement biases" https://arxiv.org/abs/2306.05685 | **따르지 않음.** writer와 편집장 모두 `REPORT_LLM_MODEL` |
| 8 | 주장마다 근거를 찾고, 못 찾으면 뺀다(원자 단위 근거 확인) | Anthropic, Reduce hallucinations: "have Claude verify each claim by finding a supporting quote … If it can’t find a quote, it must retract the claim." https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations · FActScore: "breaks a generation into a series of atomic facts" 후 근거가 있는 비율 https://arxiv.org/abs/2305.14251 · Vertex GROUNDING: "Checks for factuality and consistency against a provided source text" https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/determine-eval | **따르지 않음.** 숫자는 집합 소속만, 정성은 단어 하나 존재만 본다. 주장과 근거를 짝짓지 않는다 |
| 9 | 판정자는 원본 근거를 본다 | Anthropic Building effective agents: 에이전트는 "gain “ground truth” from the environment at each step" https://www.anthropic.com/engineering/building-effective-agents · Vertex GROUNDING은 "provided source text"와 비교 | **따르지 않음.** 편집장은 LLM이 만든 structured_facts만 본다. 원본 뉴스·provider facts·previous_report를 보지 않는다 |
| 10 | 평가-개선 루프는 기준이 분명하고 피드백이 실제로 고칠 수 있을 때 | Anthropic: evaluator-optimizer는 "particularly effective when we have clear evaluation criteria" 그리고 "iterative refinement provides measurable value", 신호는 "LLM responses can be demonstrably improved when a human articulates their feedback" · LangGraph 예제: 평가자는 `grade` + `feedback` 구조화 출력, 생성자는 "take into account the feedback: {state['feedback']}" https://docs.langchain.com/oss/python/langgraph/workflows-agents · Huang 외 2023: "LLMs struggle to self-correct their responses without external feedback", "at times, their performance even degrades after self-correction" https://arxiv.org/abs/2310.01798 | **일부 따름.** 피드백 루프와 반복 상한(7)은 있다. 그러나 writer가 직전 초안을 받지 않아 "고쳐 쓰기"가 아니라 "다시 뽑기"다. 피드백은 누적되거나(결정적) 덮어써진다(편집장). (기록) 20건 모두 한도 7회를 다 썼다(1차) |
| 11 | 실제 분포·경계 사례로 평가 세트를 만들고, 바꿀 때마다 돌린다 | Anthropic: "Be task-specific: Design evals that mirror your real-world task distribution. Don't forget to factor in edge cases!" · OpenAI: "Save examples for evals as you develop.", "Set up continuous evaluation (CE) to run evals on every change" | **따르지 않음.** 거부된 초안을 저장하지 않아 세트를 만들 재료도 남지 않는다 |
| 12 | 기준은 결과물을 보면서 정한다(기준 표류) | Shankar 외 2024: "users need criteria to grade outputs, but grading outputs helps users define criteria." https://arxiv.org/abs/2404.12272 · Hamel: "You cannot write a good judge prompt until you've seen the data." | **해당 과정 없음.** 저장된 리포트 본문 표본이 저장소에 없다(기록) |
| 13 | 반복 상한 같은 정지 조건 | Anthropic: "common to include stopping conditions (such as a maximum number of iterations)" | **따름.** `REPORT_MAX_REVISIONS=7` |
| 14 | 실패를 분류해서 센다 | Hamel: "look at examples of each type of error and classify them by hand", "calculate error rates for different dimensions" | **일부.** 9월 측정에서 사람이 한 번 분류했다. 운영 경로에는 회차별 판정 기록이 없다 |

참고(기억, 확인하지 않음): 금융 리포트용 판정자 설계를 다룬 공식 지침은 찾지 않았다. Vertex의 adaptive rubric 세부, OpenAI의 grader 엔드포인트 종료(페이지에 "grader endpoints shut down on December 15, 2026"이라고 적혀 있음)는 이 저장소와 직접 관련이 없다.

---

## C. 주인만 정할 수 있는 것

1. "좋은 리포트"의 정의. 지금 기준은 사실 정합성 위주다. 독자가 판단에 쓸 수 있는지(무엇이 있었고, 왜 중요하고, 무엇을 모르는지)를 통과 조건에 넣을지.
2. 잘못 막기와 잘못 통과 중 무엇을 더 싫어하는지. "통과 못 하면 내지 않는다"는 결정은 잘못 막기를 "그날 리포트 없음"으로 바꾼다. 하루 몇 번의 결원을 받아들일지.
3. 숫자 정제 폴백을 유지할지. 지금은 편집장을 거치지 않고 저장되어 "편집장 통과 없이는 안 나간다"는 결정과 맞지 않는다.
4. 사람 라벨을 누가, 몇 건, 어떤 기준으로 달지. 이것 없이는 편집장이 옳은지 잴 수 없다.
5. 편집장 모델을 writer와 다른 회사·다른 모델로 둘지(비용 포함, 모델 배치는 대화로 정하기로 한 사항).
6. 필수 주제 5개를 "자료가 있을 때만"으로 바꿀지, 자료를 먼저 채울지(채울 수 없는 요구가 형식·정성 게이트를 동시에 흔든다).
7. 거부된 초안과 회차별 판정을 저장할지(개인정보 없음, 저장 용량·보관 기간).
8. 권유 표현·목표가 금지를 코드 검사로 할지(법적 판단은 report-format-research-2026-12-21.md 4절, 법률 자문 필요).
