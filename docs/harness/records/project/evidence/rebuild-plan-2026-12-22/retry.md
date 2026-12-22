# "좋은 리포트가 통과될 때까지 다시 시도한다"는 방식의 점검 (2026-12-22)

목표: 미국 주식을 빼면 다른 자료의 API를 제한 없이 부를 수 있는지, 그리고 "나쁜 리포트는 내보내지 않고 좋은 리포트가 통과될 때까지 시도한다"는 방식에 결함이 있는지 근거로 판정하고, 처리 방법의 선택지를 정리한다. 저장소 파일 변경 없음, git 조작 없음, LLM·키가 필요한 호출 없음.

라벨: (실행) 이번에 돌림 · (읽음) 파일 또는 URL을 읽음 · (추론) 근거에서 끌어낸 판단 · (가정) 시뮬레이션의 입력값.

이 폴더의 파일:
- `scripts/retry_sim.py`: 시뮬레이션(표준 라이브러리만, LLM 없음). 실행: `backend/.venv/bin/python -I scripts/retry_sim.py`
- `sim_output.txt`: 위 스크립트의 전체 출력
- `raw/`: 가져온 페이지 원본(data.go.kr, OpenDART 약관·FAQ, arXiv 초록)

---

## 1. 전제 점검: "미국 주식을 빼면 API를 제한 없이 부를 수 있다"

### 1.1 다시 시도할 때 자료 API를 부르는가

- 새 설계의 입력은 DB에 저장된 장 마감 관측값과 하루 한 번 가져온 공식 발표다(과제 설명, `pipeline-editor-sources-review-2026-12-22.md` 0절). 그러면 리포트를 다시 쓰는 것은 **DB를 다시 읽고 LLM을 다시 부르는 일**이고, 자료 API는 한 번도 부르지 않는다. (추론: 설계의 정의에서 나온다. 아직 구현이 없다.)
- 지금 코드에서도 한 실행 안의 재작성 7번은 writer와 검사만 다시 돈다. 조사 에이전트·공급자 호출은 실행마다 한 번이다(읽음: `evidence/review-2026-12-22/pipeline.md` A2, "7회 재작성 모두 실패: 6 + 1 + 7 = 14", 외부 호출은 "같음"). 새 실행(다음 6시간)은 DuckDuckGo 검색과 공급자 호출을 다시 한다.
- 예전에 한도가 문제였던 것은 사실이다: "가짜 자료를 둔 이유(사용자 설명, 2026-12-21): 예전 출처의 무료 한도가 리포트가 실패해 다시 쓰는 횟수까지 감당하지 못했다." (읽음: `data-sources-research-2026-12-21.md:107`). 그 원인은 "실행마다 자료를 다시 받는 구조"였다. 미국 주식의 유무가 아니라 **관측을 저장하는 구조**가 이 문제를 없앤다. (추론)

### 1.2 공식 출처의 문서화된 한도 (2026-12-22에 가져옴)

| 출처 | 한도 | 인용과 URL | 판정 |
|---|---|---|---|
| 공공데이터포털 금융위원회_주식시세정보 (15094808) | 개발계정 10,000 / 운영계정은 활용사례 등록 뒤 증가 신청 | "트래픽 개발계정 : 10,000 / 운영계정 : 활용사례 등록시 신청하면 트래픽 증가 가능" · 오류코드 22 "API 서비스의 일일 호출 허용량을 초과했습니다" · 23 "짧은 시간에 많은 요청이 발생하여 초당 호출 허용량을 초과했습니다" · "데이터 갱신은 기준일자로부터 영업일 하루 뒤 오후 1시 이후에 업데이트됩니다." https://www.data.go.kr/data/15094808/openapi.do (실행: `raw/datago_15094808.html`) | 한도가 있다. 초당 한도의 숫자는 페이지에 없다 |
| OpenDART | 개인 일 20,000건(83종 전체 합), 분당 1,000회 이상이면 제한 가능 | FAQ "오픈API 이용한도는 어떻게 되나요?": "1. 개인 : 일 20,000건 (서비스별 한도가 아닌 오픈API 83종 전체 서비스 기준)" · "과도한 네트워크 접속(분당 1,000회 이상)은 서비스 이용이 제한될 수 있으니" · 약관 10조 4항 "오픈API 서비스는 이용횟수에 허용량 제한이 있으며, 이를 홈페이지에 게시합니다." https://opendart.fss.or.kr/cop/bbs/selectArticleDetail.do (nttId=29), https://opendart.fss.or.kr/intro/terms.do (실행: `raw/dart_faq29.html`) | 한도가 있다 |
| 한국은행 ECOS | **확인 못 함** | 공식 페이지(https://ecos.bok.or.kr/api/)는 JS 앱이라 본문이 오지 않았다. 제3자 문서의 수치는 서로 다르다(Apify 액터 설명 "약 1,000 calls/day", ecos-reader 가이드 "300 calls / 3분"). 공식 근거가 아니다 | 미확인 |
| 미국 재무부 Fiscal Data | 문서에 한도 문장 없음 | "Our API is open, meaning that it does not require a user account or registration for a token." https://fiscaldata.treasury.gov/api-documentation/ . 일별 금리 XML(home.treasury.gov)의 한도 문장은 이번에 따로 보지 않았다 | 문서화된 한도 없음(없다는 뜻은 아님) |
| 연준 RSS | 문서에 한도 문장 없음 | feeds 페이지에 이용 조건·빈도 제한 문장이 없다. https://www.federalreserve.gov/feeds/feeds.htm | 문서화된 한도 없음 |
| SEC EDGAR(참고, 미국 주식 제외 시 쓰지 않음) | 초당 10건 | "Current max request rate: 10 requests/second." (읽음: `sources-quotes.md:52`) | |

결론: **"제한 없이"는 사실이 아니다**(data.go.kr 10,000/일, DART 20,000/일, 둘 다 초당·분당 제한). 그러나 **새 설계에서는 상관이 없다**. 하루 수집은 자산당 몇 건이라 한도의 1% 아래이고(추론: 자산 수십 개 × 출처 2~3개), 다시 시도는 자료 API를 부르지 않는다.

### 1.3 다시 시도를 실제로 제한하는 것

| 자원 | 숫자 | 근거 |
|---|---|---|
| **판정자의 잘못된 통과(f)** | 모른다. 사람이 판정한 표본이 0건 | (읽음) `editor.md` A5, B2. 2절에서 이것이 가장 중요한 제한임을 보인다 |
| LLM 비용 | 파이프라인 한 번(재작성 최대 7번 포함) 평균 $0.0120(2차), $0.0127(1차), 14.4~15.4회 호출, 약 73,000토큰 | (읽음) `ai-report/report-evaluator-date-context-2026-09-19.md:28`, `report-generation-measurement-2026-09-19.md:21-22` |
| 단가(오늘) | 100만 토큰당 입력/출력: gpt-6-luna $0.10/$0.50, gpt-4o-mini $0.15/$0.60, gpt-5.6-luna $0.20/$1.20, gpt-5.4-mini $0.75/$4.50, gpt-6.1-terra $1.00/$5.00, gpt-6.2-sol $2.00/$10.00 | (읽음) https://developers.openai.com/api/docs/pricing |
| 예산 예시 | 자산 20개(가정) × 하루 상한 3회 × $0.012 = 하루 최대 $0.72, 영업일 21일이면 월 약 $15. 상한 10회면 하루 $2.40, 월 약 $50. **상한이 없으면 통과할 수 없는 날(1차 측정의 편집장 0/51)에 비용의 끝이 없다** | (추론, 산수) |
| LLM 속도 한도 | Build 등급 Luna 5,000 RPM, 2,000,000 TPM. "Each unsuccessful request can count toward your per-minute limit." SDK 기본은 "up to three attempts, including the original request" | (읽음) https://developers.openai.com/api/docs/guides/rate-limits . 한 실행이 약 80초에 73,000토큰이면 순차 실행 하나가 분당 약 55,000토큰이다. 2,000,000 TPM 안에서 30개 남짓을 동시에 돌릴 수 있다(추론). 이 규모에서는 걸리지 않는다 |
| 시간 | 실행 한 번 평균 78~83초(최대 137초). 자산 20개 × 3회 순차면 약 80분 | (읽음) 측정 기록. data.go.kr 자료가 "영업일 하루 뒤 오후 1시 이후"에 올라오므로 그날 안에 쓸 시간은 넉넉하다(추론) |
| 정지 조건 없는 호출 | LLM 호출 하나의 기본 제한 시간 600초 × 3회, 조사 에이전트 턴 상한 없음 | (읽음) `pipeline.md` A2 |

정리: 비용과 속도 한도는 이 규모에서 다시 시도를 막지 않는다. 다시 시도를 막아야 하는 이유는 **품질**이다. 판정자가 완벽하지 않으면 시도를 늘릴수록 나쁜 리포트가 더 많이 나간다(2절).

---

## 2. "통과할 때까지 다시"는 건전한가

### 2.1 유도

초안 하나에 대해(같은 리포트·같은 날):
- q = 초안이 실제로 좋을 확률
- t = 좋은 초안을 검사 전체(코드 검사 + 편집장)가 통과시킬 확률
- f = 나쁜 초안을 검사 전체가 통과시킬 확률(잘못된 통과)

루프: 통과할 때까지, 최대 N개의 초안을 뽑는다. 통과한 초안을 발행한다.

**(A) 초안이 서로 독립이고 날마다 q가 같을 때**

- 한 번에 통과할 확률 a = q·t + (1−q)·f
- 발행될 확률(수율) Y(N) = 1 − (1−a)^N
- 발행된 것 가운데 나쁜 비율 = (1−q)·f / a — **N과 무관하다.** 매 시도에서 통과하는 초안의 구성비가 같기 때문이다.
- 리포트·날 하나당 나쁜 리포트가 나갈 확률 = Y(N)·(1−q)f/a. N=1이면 (1−q)f, N→∞이면 (1−q)f/a. 즉 **나쁜 리포트의 절대 수는 최대 1/a배까지 늘어난다.** 좋은 리포트도 같은 배수로 늘어난다.
- 쓰는 초안 수의 기대값 = (1−(1−a)^N)/a

뜻: 독립이고 날이 고르면, 다시 시도는 "발행된 것의 나쁜 비율"을 바꾸지 않고 발행량만 늘린다. "나쁜 리포트는 한 편도 내보내지 않는다"가 목표라면, f>0인 한 어떤 N에서도 보장되지 않고, N을 늘릴수록 나쁜 리포트가 나가는 날이 늘어난다.

**(A0) 통과할 수 없는 날(q=0)**: 자료가 없어 필수 주제를 채울 수 없거나, 프롬프트끼리 모순이거나, 판정자가 근거를 못 보는 경우. 이때 발행되는 것은 전부 나쁘다. P(나쁜 리포트 발행) = 1 − (1−f)^N → N이 크면 1. **"통과할 때까지"는 이런 날에 나쁜 리포트를 거의 확실하게 내보낸다.**

**(B) 날마다 다를 때(혼합)**: 비율 u의 날은 통과할 수 없고(q=0) 나머지는 q로 쓴다. 발행된 것의 나쁜 비율 = [u·Y_U + (1−u)·Y_F·b_F] / [u·Y_U + (1−u)·Y_F]. 좋은 날은 몇 번 안에 통과해 Y_F가 일찍 1에 닿고, 나쁜 날의 Y_U = 1−(1−f)^N은 N과 함께 계속 오른다. 그래서 **N이 커질수록 발행된 것의 나쁜 비율이 오른다.** 다시 시도가 골라 내는 것은 "판정자를 속인 초안"이다.

**(E) 늦게 통과한 것은 의심스럽다**: 같은 혼합에서 k번째에 처음 통과한 초안이 나쁠 확률은 k와 함께 오른다(베이즈). 거절이 쌓일수록 "오늘은 통과할 수 없는 날"일 사후확률이 오르기 때문이다.

**(D) 작성자가 판정자의 지적에 맞춰 가는 경우(예시, 가정)**: 지적을 받은 다시 쓰기가 "옳아지는" 대신 "판정자가 좋아하는 모양"으로 가면 f가 시도마다 커진다. f_k = f·g^(k−1)로 두면 나쁜 비율이 N과 함께 오른다. 실제 g는 모른다. Gao 외(2022)의 과최적화와 같은 방향의 효과를 보이려는 예시다.

### 2.2 결과 (실행: `scripts/retry_sim.py`, 공식 값과 몬테카를로 20만 회가 일치)

표 1. 독립 초안, t=0.9 (발행 확률 / 발행된 것 중 나쁜 비율 / 리포트·날당 나쁜 발행 확률)

| q, f | N=1 | N=3 | N=7 | N=21 | N=50 |
|---|---|---|---|---|---|
| q=0.2, f=0.05 | 22.0% / 18.2% / 4.0% | 52.5% / 18.2% / 9.6% | 82.4% / 18.2% / 15.0% | 99.5% / 18.2% / 18.1% | 100% / 18.2% / 18.2% |
| q=0.5, f=0.05 | 47.5% / 5.3% / 2.5% | 85.5% / 5.3% / 4.5% | 98.9% / 5.3% / 5.2% | 100% / 5.3% / 5.3% | 100% / 5.3% / 5.3% |
| q=0.05, f=0.05 | 9.3% / 51.4% / 4.8% | 25.3% / 51.4% / 13.0% | 49.3% / 51.4% / 25.3% | 87.0% / 51.4% / 44.7% | 99.2% / 51.4% / 51.0% |

표 2. 통과할 수 없는 날(q=0): 나쁜 리포트가 나갈 확률

| f | N=3 | N=7 | N=21 | N=50 | N=200 |
|---|---|---|---|---|---|
| 0.02 | 5.9% | 13.2% | 34.6% | 63.6% | 98.2% |
| 0.05 | 14.3% | 30.2% | 65.9% | 92.3% | 100% |
| 0.10 | 27.1% | 52.2% | 89.1% | 99.5% | 100% |

표 3. 혼합(좋은 날 q=0.5, t=0.9): 발행 확률 / 발행된 것 중 나쁜 비율

| u, f | N=1 | N=3 | N=7 | N=21 | N=50 |
|---|---|---|---|---|---|
| u=0.25, f=0.02 | 35.0% / 3.6% | 64.7% / 4.4% | 77.3% / 6.3% | 83.6% / 12.3% | 90.9% / 19.3% |
| u=0.25, f=0.05 | 36.9% / 8.5% | 67.7% / 10.3% | 81.7% / 14.0% | 91.5% / 22.3% | 98.1% / 27.6% |
| u=0.5, f=0.05 | 26.3% / 14.3% | 49.9% / 18.8% | 64.5% / 27.4% | 83.0% / 42.9% | 96.2% / 50.7% |

표 4. 혼합에서 k번째에 처음 통과한 초안이 나쁠 확률 (u=0.25)

| f | k=1 | k=3 | k=5 | k=7 | k=10 |
|---|---|---|---|---|---|
| 0.02 | 3.6% | 6.6% | 15.5% | 35.5% | 76.1% |
| 0.05 | 8.5% | 15.0% | 31.2% | 57.6% | 88.6% |

표 4는 좋은 날의 q·t가 높아(a≈0.47) 좋은 날이 일찍 통과한다는 가정에 기댄다. 좋은 날의 q가 낮으면 곡선이 완만해진다.

### 2.3 측정된 기록이 말하는 것: 지난 실패 대부분은 다시 시도로 고칠 수 없었다

| 기록(2026-09-19, gpt-4o-mini) | 다시 시도로 풀리나 | 근거 |
|---|---|---|
| 1차: 편집장 51번 호출에 PASS 0. 원인은 프롬프트에 오늘 날짜가 없어 "현재 시점이 2023년"으로 판단 | **아니오.** 코드를 고치자(날짜 제공) 2차에서 5/47 | (읽음) `report-generation-measurement-2026-09-19.md:34,39`, `report-evaluator-date-context-2026-09-19.md:26` |
| 2차: 편집장 거부 6건 중 5건이 "'6시간 전' 표현이 모호" — 작성 프롬프트가 그 표현을 예시로 준다 | **아니오.** 프롬프트 모순. writer는 직전 초안 없이 같은 프롬프트로 처음부터 다시 쓴다(온도 0.2) | (읽음) 같은 문서 :34, `editor.md` A3.1 |
| 005930.KS: 두 측정 8번 실행 모두 거부. 거부된 실행은 한도 7번을 다 쓰므로 초안 56개, 통과 0 | **아니오.** 원인은 자료가 없는 필수 주제(형식 게이트)와 편집장 | (읽음) `report-format-and-inputs-research-2026-12-22.md:352,367`, `report-evaluator-date-context-2026-09-19.md:35`. (실행) 초안이 독립이라 가정하면 통과 확률이 5%일 때 56개 모두 실패할 확률 0.057, 10%면 0.0027. 95% 상한은 3/56 ≈ 5.4%. 초안끼리 상관이 있으면 이 상한은 더 약하다 |
| XAU 1차 4/4 거부(필수 주제 "계절성"), 2차 4/4 통과 | 1차 실패는 편집장 날짜 결함과 자료 없는 주제가 원인. 코드 수정으로 바뀜 | (읽음) 같은 문서 |
| 2차 정상 통과 5건의 재작성 횟수: 1, 1, 3, 5, 7 | 표 4에 따르면 5번·7번째의 통과가 가장 의심스럽다. 사람 판정이 없어 맞는지 모른다 | (읽음) `report-evaluator-date-context-2026-09-19.md:29` |
| 숫자 정제 폴백: 저장된 10건 중 5건이 편집장을 거치지 않음 | 다시 시도와 별개로 "편집장 미통과는 내보내지 않는다"와 충돌 | (읽음) `editor.md` A2 |

뜻: 지난 측정의 실패는 운이 아니라 구조(날짜 누락, 프롬프트 모순, 자료 없는 필수 주제)였다. "통과할 때까지"로 시도를 늘렸다면 이 결함들은 그대로 두고, 판정자가 어쩌다 놓친 초안을 내보냈을 것이다.

---

## 3. 문헌과 공급자 지침 (2026-12-22에 가져옴)

| 주제 | 인용 | URL |
|---|---|---|
| 불완전한 검증자로 다시 뽑기의 한계 | "this approach is fundamentally limited when verifiers are imperfect and have a non-zero probability of producing false positives. Resampling cannot decrease this probability, so it imposes an upper bound to the accuracy of resampling-based inference scaling, regardless of compute budget." · "Empirical results show that optimal sampling attempts are often fewer than 10, as the negative utility of false positives outweighs benefits" (Stroebl, Kapoor, Narayanan 2024, 코드와 단위 테스트에서 잰 것) | https://arxiv.org/abs/2411.17501 |
| 대리 판정자에 대한 과최적화 | "Because the reward model is an imperfect proxy, optimizing its value too much can hinder ground truth performance, in accordance with Goodhart's law." best-of-n 표본 추출도 다룬다 (Gao, Schulman, Hilton 2022) | https://arxiv.org/abs/2210.10760 |
| 고른 것은 기대보다 나쁘다 | 최적화자의 저주: 추정치로 순위를 매겨 1등을 고르면 추정이 편향되지 않아도 실현 값이 추정보다 낮다. 처방은 "disciplined skepticism"(베이즈 조정) (Smith & Winkler 2006, Management Science 52(3)). 초록 전체는 인용 길이 제한으로 요약만 가져옴 | https://ideas.repec.org/a/inm/ormnsc/v52y2006i3p311-322.html |
| 검증자가 없으면 선택이 정체 | "In domains without automatic verifiers, we find that common methods for picking from a sample collection (majority voting and reward models) plateau beyond several hundred samples" (Brown 외 2024) | https://arxiv.org/abs/2407.21787 |
| 검증자가 좋으면 best-of-N이 효과 | "At test time, we generate many candidate solutions and select the one ranked highest by the verifier. We demonstrate that verification significantly improves performance on GSM8K" (Cobbe 외 2021, 학습된 검증자) | https://arxiv.org/abs/2110.14168 |
| 외부 피드백 없는 자기 수정 | "LLMs struggle to self-correct their responses without external feedback, and at times, their performance even degrades after self-correction." (Huang 외 2023) | https://arxiv.org/abs/2310.01798 |
| 자기 수정이 되는 조건 | "(1) no prior work demonstrates successful self-correction with feedback from prompted LLMs, except for studies in tasks that are exceptionally suited for self-correction, (2) self-correction works well in tasks that can use reliable external feedback, and (3) large-scale fine-tuning enables self-correction." (Kamoi 외 2024) | https://arxiv.org/abs/2406.01297 |
| 되는 쪽의 증거 | Self-Refine: "outputs generated with Self-Refine are preferred by humans and automatic metrics ... improving by ~20% absolute on average" (Madaan 외 2023) · Reflexion: "Reflexion achieves a 91% pass@1 accuracy on the HumanEval" — 피드백은 컴파일러·테스트 같은 환경 신호를 포함 (Shinn 외 2023) | https://arxiv.org/abs/2303.17651 , https://arxiv.org/abs/2303.11366 |
| 평가-개선 루프의 조건과 정지 | evaluator-optimizer는 "particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value." · "common to include stopping conditions (such as a maximum number of iterations) to maintain control." · 병렬화의 "Voting: Running the same task multiple times to get diverse outputs." (Anthropic) | https://www.anthropic.com/engineering/building-effective-agents |
| LangGraph 예제 | "This loop continues until an acceptable response is generated." 예제 코드에는 반복 상한이 없다(가져온 요약 기준) | https://docs.langchain.com/oss/python/langgraph/workflows-agents |
| 여러 번 돌려 비교 | "Best-of-N verification: Run Claude through the same prompt multiple times and compare the outputs. Inconsistencies across outputs could indicate hallucinations." · "Allow Claude to say “I don’t know”" (Anthropic 문서) — 같은 여러 번 돌리기를 "고르기"가 아니라 "불일치 탐지"에 쓴다 | https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations |
| 판정자를 사람과 맞춤 | "Use human feedback to calibrate automated scoring." · "Use the most capable model to grade if you can." · "Save examples for evals as you develop." · 편향: "Position bias (response order), verbosity bias" (OpenAI) | https://developers.openai.com/api/docs/guides/evaluation-best-practices |
| 다른 모델로 판정 | (읽음, 오늘 다시 가져오지 않음) Anthropic 예제 주석 "Generally best practice to evaluate with a different model from the one used to generate the evaluated output", Panickssery 외 2024 자기 선호 | `evidence/review-2026-12-22/editor.md` B7 |
| 재시도 예산 | "we implement a per-request retry budget of up to three attempts" · 클라이언트별 재시도 비율 10% 상한(요약으로 가져옴) · 여러 층에서 각자 재시도하면 폭증하므로 바로 위 층만 재시도 (Google SRE) | https://sre.google/sre-book/handling-overload/ |
| 재시도의 원칙 | "Retries are "selfish."" · "client errors should not be retried with the same request because they aren't going to succeed later" · "Jitter adds some amount of randomness to the backoff" · "our best practice is to retry at a single point in the stack." · "APIs with side effects aren't safe to retry unless they provide idempotency." (AWS Builders' Library) | https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter |
| 회로 차단기 | "an application shouldn't continually retry an operation that's unlikely to succeed." · "the retry logic should be sensitive to any exceptions that the circuit breaker returns and stop retry attempts if the circuit breaker indicates that a fault isn't transient." · 열린 상태에서 "return a default value that's meaningful to the application", 상태가 바뀔 때 "alert an administrator" (Microsoft Azure) | https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker |
| 처리 못 한 것을 따로 보관 | "DLQs are useful for debugging your application because you can isolate unconsumed messages to determine why processing did not succeed." · `maxReceiveCount`가 넘으면 DLQ로 옮긴다 (AWS SQS) | https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html |
| 무제한 소비 | (읽음) OWASP LLM10 "Set timeouts and throttle processing for resource-intensive operations" | `evidence/review-2026-12-22/pipeline.md` D |

문헌의 요지: 다시 시도가 효과가 있는 것은 **피드백이 믿을 만한 외부 신호일 때**(테스트, 결정적 검사)다. 판정자가 모델이고 사람과 맞춰 보지 않았으면 다시 뽑기는 판정자의 잘못된 통과를 골라 낸다. 시도 횟수의 최적값은 대개 작다(코드 과제에서 10 미만).

---

## 4. 처리 방법의 선택지

### 4.1 실패를 먼저 나눈다

| 실패의 종류 | 예(이 저장소) | 처리 | 근거 |
|---|---|---|---|
| 자료 없음(전제 조건) | 005930의 필수 주제, 계절성, 비어 있는 밸류에이션 | **LLM을 부르기 전에** 코드가 판정한다. 그 절을 빼거나 "자료 없음"으로 쓰고, 그래도 쓸 것이 없으면 그날은 시작하지 않는다. 다시 시도하지 않는다 | AWS "client errors should not be retried", Azure "shouldn't continually retry an operation that's unlikely to succeed", Anthropic "Allow Claude to say I don't know". 이 저장소의 005930 0/56 |
| 결정적 규칙 위반 | 형식 제목, 근거 없는 숫자, 권유 표현 | (가) 직전 초안과 정확한 위반 목록을 주고 고쳐 쓰게 한다(1~2번). (나) 코드가 맡는다: 제목·숫자·날짜는 DB 값으로 코드가 채우고 모델은 문장만 쓴다 | Kamoi (2) "reliable external feedback". 지금 writer는 직전 초안을 받지 않는다(`editor.md` A1). (나)는 추론 |
| 판정자의 거부 | 편집장 FAIL | 제한된 재생성(1~2번). 거부 사유를 기준별로 남긴다. 같은 사유가 반복되면 프롬프트·판정 기준의 결함으로 올린다 | Stroebl "often fewer than 10", Huang, Gao. 2차 측정 "6시간 전" 5/6 |
| 인프라 오류 | 429, 시간 초과, 5xx, 공급자 예외 | 호출 단위로 지수 백오프 + 지터, 최대 3번, 한 층에서만. 발행은 (자산, 자료 날짜, 종류) 유일 키로 멱등하게 | OpenAI rate-limits, SRE, AWS. LangGraph `retry_policy`(`pipeline.md` D) |
| 계통적 실패 | 같은 자산이 며칠 연속 실패, 같은 날 여러 자산이 같은 사유로 실패 | 회로 차단: 그 자산(또는 전체)의 생성을 멈추고 주인에게 알린다. 운이 아니라 결함으로 본다 | Azure circuit breaker. 1차 측정의 0/51이 이 경우 |

### 4.2 상한과 예산

| 선택지 | 장점 | 대가 | 근거 |
|---|---|---|---|
| 리포트·날당 초안 상한(예: 결정적 수리 2 + 판정 재생성 1~2) | 나쁜 발행의 절대 수와 비용을 묶는다 | 좋은 날의 수율이 조금 준다(표 1에서 q=0.5면 N=3에 85.5%) | 표 1~4, Stroebl |
| 하루 전체 예산(달러, 호출 수) | 결함이 있는 날의 비용을 묶는다 | 한도에 걸린 자산은 그날 리포트 없음 | OWASP LLM10, Anthropic 정지 조건 |
| 상한 없음("통과할 때까지") | 수율 최대 | 통과할 수 없는 날에 나쁜 리포트가 거의 확실히 나감(표 2), 결함이 있는 날 비용 무한 | 2절 |
| 늦은 통과를 따로 다룸(k번째 이후 통과는 보류하거나 다른 판정자로 한 번 더) | 표 4의 위험을 줄인다 | 판정 비용, 보류된 날의 공백 | (추론) 표 4, Smith & Winkler |

### 4.3 아무것도 통과하지 못한 날 독자가 보는 것

| 선택지 | 장점 | 대가 | 근거 |
|---|---|---|---|
| 어제 리포트를 날짜를 크게 표시해 둔다 | 화면이 비지 않는다 | 오래된 판단을 현재로 오해할 위험. 날짜 표시가 필수 | (추론) |
| "오늘 리포트 없음"과 사유의 종류(자료 없음, 검사 미통과) | 정직하다. 주인의 "나쁜 리포트는 내지 않는다"와 맞다 | 빈 날이 보인다 | Azure "inform users of the temporary unavailability" |
| 모델 없이 코드가 만드는 자료 페이지(종가, 등락, 그날의 공시 제목과 링크, 출처 표시) | 판정자가 필요 없는 결정적 출력. 공시가 있는 날의 정보는 전달된다 | 해석이 없다. 공공누리 1유형 출처 표시 필요 | Azure "return a default value that's meaningful", (추론) |
| 위 셋의 조합(자료 페이지 + 리포트 없음 안내 + 어제 리포트 링크) | | 화면 작업 | (추론) |

### 4.4 기록과 알림

- 모든 시도를 저장한다: 입력 스냅숏 id, 프롬프트 버전, 모델, 초안, 검사별·기준별 판정과 사유, 비용·시간. 이것 없이는 f와 t를 잴 수 없고, 상한을 정할 근거도 없다. (OpenAI "Save examples for evals as you develop", SQS DLQ "isolate ... to determine why processing did not succeed")
- 알림: 같은 자산이 영업일 k일 연속 실패, 또는 하루에 대상의 x% 이상이 같은 사유로 실패하면 주인에게 알리고 그 자산을 멈춘다(회로 차단). k와 x는 주인이 정한다. (Azure)

### 4.5 판정자와 후보 생성 방식

| 선택지 | 장점 | 대가 | 근거 |
|---|---|---|---|
| 판정자를 작성 모델과 다르게 | 자기 선호를 피한다. 잘못된 통과가 작성자의 잘못과 덜 상관될 것(추론) | 키, 비용 | `editor.md` B7, OpenAI "most capable model to grade" |
| 판정자에게 원본 자료(DB 관측, 공시 원문)를 준다 | 모르는 것을 판정하지 않는다 | 프롬프트 길이 | `editor.md` B9 |
| 직렬 수리(직전 초안 + 결정적 위반 목록) | 믿을 만한 외부 피드백으로 실제로 고친다 | 시간이 직렬로 든다 | Kamoi (2), Reflexion |
| 직렬 재생성(판정자의 말로) | 단순 | 작성자가 판정자에 맞춰 가는 위험(표 D, 예시), Huang | Gao, Huang |
| 병렬 후보 여러 개 + 판정자가 고름 | 시간이 짧다 | 다시 뽑기와 같은 선택 효과. 점수로 고르면 최적화자의 저주. N개 비용을 늘 쓴다 | Stroebl, Gao, Smith & Winkler |
| 병렬 후보 여러 개를 "고르기" 대신 "일치 확인"에 | 후보끼리 사실이 어긋나면 발행하지 않는 보수적 신호 | 비용 N배, 표현 차이와 사실 차이를 가를 기준 필요 | Anthropic "Best-of-N verification ... Inconsistencies across outputs could indicate hallucinations" |

---

## 5. 판정

**조건부로만 건전하다.** 지금 표현 그대로("좋은 리포트가 통과될 때까지")는 결함이 있다.

결함의 핵심: 루프가 멈추는 조건은 "좋은 리포트가 나왔다"가 아니라 "판정자가 통과시켰다"다. 판정자의 잘못된 통과 f가 0이 아니면:
1. 통과할 수 없는 날(자료 없음, 프롬프트 모순, 판정자가 근거를 못 봄)에는 시도를 늘릴수록 나쁜 리포트가 나갈 확률이 1에 다가간다(표 2). 지난 측정의 실패 대부분이 이 종류였다(2.3절).
2. 날마다 사정이 다르면 발행된 리포트 중 나쁜 비율도 시도 수와 함께 오른다(표 3). 늦게 통과한 것일수록 의심스럽다(표 4).
3. 독립이고 고른 경우에도 나쁜 리포트의 절대 수는 늘어난다(표 1).
4. 상한이 없으면 통과할 수 없는 날에 비용과 시간이 끝나지 않는다(1차 측정 0/51).

그리고 전제("미국 주식을 빼면 API를 제한 없이")는 틀렸지만 상관이 없다. 한도는 있고(10,000/일, 20,000/일), 저장된 관측을 쓰면 다시 시도는 자료 API를 부르지 않는다. 제한은 API가 아니라 판정자의 정확도다.

건전해지는 조건:
1. 실패를 나누고 다시 시도할 수 있는 종류만 다시 시도한다(4.1).
2. 자료가 없는 절은 LLM 전에 코드가 막는다.
3. 결정적 위반은 다시 뽑지 말고 직전 초안과 위반 목록으로 고치거나, 코드가 맡는다.
4. 리포트·날당, 하루 전체의 작은 상한과 예산이 있다.
5. 사람이 판정한 표본으로 f와 t를 잰 뒤에 상한을 정한다. 재기 전에는 상한을 늘릴 근거가 없다.
6. 모든 시도와 판정을 저장한다.
7. 계통적 실패에 회로 차단과 알림이 있다.
8. 통과 못 한 날 독자가 볼 것이 정해져 있다.
9. 판정자는 작성자와 다르고 원본 자료를 본다.
10. 발행은 (자산, 자료 날짜, 종류) 유일 키로 멱등하다.
11. 숫자 정제 폴백처럼 판정자를 건너뛰는 저장 경로가 없다.

## 6. 주인이 정할 것

1. 리포트·날당 상한(결정적 수리 몇 번, 판정 재생성 몇 번)과 하루 예산.
2. 통과 못 한 날의 화면(어제 리포트, 없음 안내, 코드가 만든 자료 페이지, 조합).
3. 회로 차단의 기준(연속 며칠, 하루 몇 %)과 알림 경로.
4. 늦은 통과를 따로 다룰지(몇 번째 이후, 어떻게).
5. 사람 판정 표본을 누가, 몇 건 만들지. f를 모르면 상한의 근거도 없다.
6. 직렬 수리, 직렬 재생성, 병렬 후보 중 무엇을 쓸지.
7. 시도 기록의 보관 범위와 기간.

## 7. 확인하지 못한 것

- f와 t의 실제 값(사람 판정 0건). 모든 표는 가정한 f, t, q, u로 계산한 것이다.
- 초안끼리의 상관의 실제 크기. 005930의 3/56 상한은 독립 가정이다.
- 작성자가 판정자에 맞춰 가는 효과(g)가 실제로 있는지. 표 D는 예시다.
- ECOS의 공식 호출 한도(페이지가 JS라 본문을 못 받음). 재무부 일별 금리 XML 페이지의 한도 문장(이번에 따로 보지 않음). data.go.kr의 초당 한도 숫자.
- OpenAI 속도 한도 표의 "Luna" 행이 `gpt-6-luna`인지, `gpt-5.4-mini`의 한도(표에 없음). 무료 등급은 속도 한도 표에 행이 없다.
- gpt-6-luna의 실행당 비용 $0.0089는 `pr-model-role-placement-plan-2026-12-21.md`의 추정이다. 잰 것은 gpt-4o-mini의 $0.012뿐이다.
- SRE 책의 10% 재시도 예산 문장은 가져온 요약이고 원문 그대로가 아니다. Smith & Winkler는 인용 길이 제한으로 요약만 가져왔다.
- 한국 위주로 바꿨을 때의 대상 자산 수(예산 예시의 20은 가정).

---

## 부록 A. 시뮬레이션 스크립트 (`scripts/retry_sim.py`)

전체 소스는 같은 폴더의 `scripts/retry_sim.py`에 있다. 다섯 부분: `iid`(A, A0), `mixture`(B), `adaptive`(D), `mc_iid`(몬테카를로 검사), E절의 `bad_given_pass_at`.

## 부록 B. 출력

전체는 `sim_output.txt`. 몬테카를로 검사(20만 회, seed 7):

```
q=0.2 t=0.9 f=0.05 N=7: MC yield  82.5% vs formula  82.4%; MC bad|pub  18.2% vs formula  18.2%
q=0.2 t=0.9 f=0.05 N=50: MC yield 100.0% vs formula 100.0%; MC bad|pub  18.1% vs formula  18.2%
q=0.0 t=0.9 f=0.05 N=21: MC yield  66.0% vs formula  65.9%; MC bad|pub 100.0% vs formula 100.0%
q=0.5 t=0.9 f=0.1 N=3: MC yield  87.5% vs formula  87.5%; MC bad|pub  10.0% vs formula  10.0%
```

표 D(예시, q=0.2 t=0.9 f=0.05; 발행 / 나쁜 비율):

```
g=1.0  N=7: 82.4% / 18.2%   N=21: 99.5% / 18.2%
g=1.2  N=7: 87.2% / 25.2%   N=21: 100% / 28.6%
g=1.5  N=7: 96.6% / 37.0%   N=21: 100% / 38.5%
```

## 부록 C. 스크립트 전문

```python
"""Selection effect of 'retry until the judge passes'. Stdlib only, no LLM.

Model (per draft):
  q = P(draft is good)            (writer quality on that report-day)
  t = P(judge+gates accept | good) (true-accept rate)
  f = P(judge+gates accept | bad)  (false-accept rate)
Loop: draw drafts until one is accepted or N drafts are spent. Accepted draft is published.
"""
import random

def iid(q, t, f, N):
    a = q * t + (1 - q) * f
    y = 1 - (1 - a) ** N
    bad_share = (1 - q) * f / a if a else float("nan")
    drafts = (1 - (1 - a) ** N) / a if a else N
    return dict(yield_=y, bad_share=bad_share, bad_per_day=y * bad_share, good_per_day=y * (1 - bad_share), drafts=drafts)

def mixture(u, q, t, f, N):
    """Fraction u of report-days are unfixable (q=0: missing data, prompt contradiction, judge blind input)."""
    U = iid(0.0, t, f, N)
    F = iid(q, t, f, N)
    pub = u * U["yield_"] + (1 - u) * F["yield_"]
    bad = u * U["yield_"] * 1.0 + (1 - u) * F["yield_"] * F["bad_share"]
    return dict(yield_=pub, bad_share=bad / pub if pub else float("nan"), bad_per_day=bad)

def adaptive(q, t, f, g, N):
    """Illustrative assumption: each rewrite that sees the judge's objection makes bad drafts g times likelier
    to pass the judge (writer learns to satisfy the judge, not to be right). f_k = min(1, f*g**(k-1))."""
    alive, pub_good, pub_bad = 1.0, 0.0, 0.0
    for k in range(1, N + 1):
        fk = min(1.0, f * g ** (k - 1))
        pub_good += alive * q * t
        pub_bad += alive * (1 - q) * fk
        alive *= 1 - (q * t + (1 - q) * fk)
    y = pub_good + pub_bad
    return dict(yield_=y, bad_share=pub_bad / y if y else float("nan"), bad_per_day=pub_bad)

def mc_iid(q, t, f, N, trials, rng):
    pub = bad = 0
    for _ in range(trials):
        for _ in range(N):
            good = rng.random() < q
            if rng.random() < (t if good else f):
                pub += 1
                bad += (not good)
                break
    return pub / trials, (bad / pub if pub else float("nan"))

def pct(x):
    return f"{100*x:5.1f}%"

Ns = [1, 3, 7, 21, 50, 200]

print("== A. Independent drafts: yield, bad share among published, bad publications per report-day ==")
print("q    t    f     " + "  ".join(f"N={n:<3} yield/bad-share/bad-per-day" for n in Ns[:1]) + " ... (one row per N below)")
for q in (0.05, 0.2, 0.5, 0.8):
    for f in (0.02, 0.05, 0.1, 0.2):
        t = 0.9
        row = [f"q={q:<4} t={t} f={f:<4}"]
        for n in Ns:
            r = iid(q, t, f, n)
            row.append(f"N={n}: Y {pct(r['yield_'])} bad|pub {pct(r['bad_share'])} bad/day {pct(r['bad_per_day'])}")
        print(" | ".join(row))
print()

print("== A0. Unfixable report-day (q=0, e.g. 005930 required topics with no data): every publication is bad ==")
for f in (0.01, 0.02, 0.05, 0.1):
    print(f"f={f:<4} " + "  ".join(f"N={n}: P(bad published) {pct(iid(0,0.9,f,n)['yield_'])}" for n in Ns))
print()

print("== B. Mixed days: u = share of report-days that are unfixable (q=0); fixable days q=0.5, t=0.9 ==")
for u in (0.1, 0.25, 0.5):
    for f in (0.02, 0.05, 0.1):
        print(f"u={u:<4} f={f:<4} " + "  ".join(
            f"N={n}: Y {pct(m['yield_'])} bad|pub {pct(m['bad_share'])}" for n in Ns for m in [mixture(u, 0.5, 0.9, f, n)]))
print()

print("== D. Illustrative: writer adapts to judge objections (bad drafts' pass rate x g per rewrite), q=0.2 t=0.9 f=0.05 ==")
for g in (1.0, 1.2, 1.5):
    print(f"g={g:<4} " + "  ".join(
        f"N={n}: Y {pct(m['yield_'])} bad|pub {pct(m['bad_share'])}" for n in Ns for m in [adaptive(0.2, 0.9, 0.05, g, n)]))
print()

print("== Monte Carlo check of A (200,000 report-days each, seed 7) ==")
rng = random.Random(7)
for (q, t, f, n) in [(0.2, 0.9, 0.05, 7), (0.2, 0.9, 0.05, 50), (0.0, 0.9, 0.05, 21), (0.5, 0.9, 0.1, 3)]:
    y, b = mc_iid(q, t, f, n, 200_000, rng)
    c = iid(q, t, f, n)
    print(f"q={q} t={t} f={f} N={n}: MC yield {pct(y)} vs formula {pct(c['yield_'])}; MC bad|pub {pct(b) if b==b else '  n/a'} vs formula {pct(c['bad_share']) if c['bad_share']==c['bad_share'] else 'n/a'}")
print()

print("== Measured history: 005930.KS, 8 pipeline runs x 7 drafts = 56 drafts, 0 passed ==")
for p in (0.01, 0.03, 0.05, 0.1):
    print(f"if per-draft pass prob were {p}: P(0 of 56) = {(1-p)**56:.4f}")
print("rule-of-three 95% upper bound on per-draft pass prob (assumes independent drafts): 3/56 =", round(3/56, 4))
print("run 2 editor: 5 PASS of 47 calls =", round(5/47, 3), "; run 1 editor: 0 of 51 (date bug, systematic)")

print()
print("== E. Mixed days: P(published draft is bad | it passed on attempt k)  (q=0.5 on fixable days, t=0.9) ==")
def bad_given_pass_at(u, q, t, f, k):
    aF = q * t + (1 - q) * f
    aU = f
    # probability of first pass exactly at attempt k, and of it being bad
    pF = (1 - aF) ** (k - 1)
    pU = (1 - aU) ** (k - 1)
    bad = u * pU * f + (1 - u) * pF * (1 - q) * f
    allp = u * pU * aU + (1 - u) * pF * aF
    return bad / allp
for u in (0.1, 0.25, 0.5):
    for f in (0.02, 0.05, 0.1):
        print(f"u={u:<4} f={f:<4} " + "  ".join(f"k={k}: {pct(bad_given_pass_at(u,0.5,0.9,f,k))}" for k in (1, 2, 3, 5, 7, 10, 21)))
```

## 부록 D. 출력 전문

```
== A. Independent drafts: yield, bad share among published, bad publications per report-day ==
q    t    f     N=1   yield/bad-share/bad-per-day ... (one row per N below)
q=0.05 t=0.9 f=0.02 | N=1: Y   6.4% bad|pub  29.7% bad/day   1.9% | N=3: Y  18.0% bad|pub  29.7% bad/day   5.3% | N=7: Y  37.1% bad|pub  29.7% bad/day  11.0% | N=21: Y  75.1% bad|pub  29.7% bad/day  22.3% | N=50: Y  96.3% bad|pub  29.7% bad/day  28.6% | N=200: Y 100.0% bad|pub  29.7% bad/day  29.7%
q=0.05 t=0.9 f=0.05 | N=1: Y   9.3% bad|pub  51.4% bad/day   4.8% | N=3: Y  25.3% bad|pub  51.4% bad/day  13.0% | N=7: Y  49.3% bad|pub  51.4% bad/day  25.3% | N=21: Y  87.0% bad|pub  51.4% bad/day  44.7% | N=50: Y  99.2% bad|pub  51.4% bad/day  51.0% | N=200: Y 100.0% bad|pub  51.4% bad/day  51.4%
q=0.05 t=0.9 f=0.1  | N=1: Y  14.0% bad|pub  67.9% bad/day   9.5% | N=3: Y  36.4% bad|pub  67.9% bad/day  24.7% | N=7: Y  65.2% bad|pub  67.9% bad/day  44.2% | N=21: Y  95.8% bad|pub  67.9% bad/day  65.0% | N=50: Y  99.9% bad|pub  67.9% bad/day  67.8% | N=200: Y 100.0% bad|pub  67.9% bad/day  67.9%
q=0.05 t=0.9 f=0.2  | N=1: Y  23.5% bad|pub  80.9% bad/day  19.0% | N=3: Y  55.2% bad|pub  80.9% bad/day  44.7% | N=7: Y  84.7% bad|pub  80.9% bad/day  68.5% | N=21: Y  99.6% bad|pub  80.9% bad/day  80.6% | N=50: Y 100.0% bad|pub  80.9% bad/day  80.9% | N=200: Y 100.0% bad|pub  80.9% bad/day  80.9%
q=0.2  t=0.9 f=0.02 | N=1: Y  19.6% bad|pub   8.2% bad/day   1.6% | N=3: Y  48.0% bad|pub   8.2% bad/day   3.9% | N=7: Y  78.3% bad|pub   8.2% bad/day   6.4% | N=21: Y  99.0% bad|pub   8.2% bad/day   8.1% | N=50: Y 100.0% bad|pub   8.2% bad/day   8.2% | N=200: Y 100.0% bad|pub   8.2% bad/day   8.2%
q=0.2  t=0.9 f=0.05 | N=1: Y  22.0% bad|pub  18.2% bad/day   4.0% | N=3: Y  52.5% bad|pub  18.2% bad/day   9.6% | N=7: Y  82.4% bad|pub  18.2% bad/day  15.0% | N=21: Y  99.5% bad|pub  18.2% bad/day  18.1% | N=50: Y 100.0% bad|pub  18.2% bad/day  18.2% | N=200: Y 100.0% bad|pub  18.2% bad/day  18.2%
q=0.2  t=0.9 f=0.1  | N=1: Y  26.0% bad|pub  30.8% bad/day   8.0% | N=3: Y  59.5% bad|pub  30.8% bad/day  18.3% | N=7: Y  87.8% bad|pub  30.8% bad/day  27.0% | N=21: Y  99.8% bad|pub  30.8% bad/day  30.7% | N=50: Y 100.0% bad|pub  30.8% bad/day  30.8% | N=200: Y 100.0% bad|pub  30.8% bad/day  30.8%
q=0.2  t=0.9 f=0.2  | N=1: Y  34.0% bad|pub  47.1% bad/day  16.0% | N=3: Y  71.3% bad|pub  47.1% bad/day  33.5% | N=7: Y  94.5% bad|pub  47.1% bad/day  44.5% | N=21: Y 100.0% bad|pub  47.1% bad/day  47.1% | N=50: Y 100.0% bad|pub  47.1% bad/day  47.1% | N=200: Y 100.0% bad|pub  47.1% bad/day  47.1%
q=0.5  t=0.9 f=0.02 | N=1: Y  46.0% bad|pub   2.2% bad/day   1.0% | N=3: Y  84.3% bad|pub   2.2% bad/day   1.8% | N=7: Y  98.7% bad|pub   2.2% bad/day   2.1% | N=21: Y 100.0% bad|pub   2.2% bad/day   2.2% | N=50: Y 100.0% bad|pub   2.2% bad/day   2.2% | N=200: Y 100.0% bad|pub   2.2% bad/day   2.2%
q=0.5  t=0.9 f=0.05 | N=1: Y  47.5% bad|pub   5.3% bad/day   2.5% | N=3: Y  85.5% bad|pub   5.3% bad/day   4.5% | N=7: Y  98.9% bad|pub   5.3% bad/day   5.2% | N=21: Y 100.0% bad|pub   5.3% bad/day   5.3% | N=50: Y 100.0% bad|pub   5.3% bad/day   5.3% | N=200: Y 100.0% bad|pub   5.3% bad/day   5.3%
q=0.5  t=0.9 f=0.1  | N=1: Y  50.0% bad|pub  10.0% bad/day   5.0% | N=3: Y  87.5% bad|pub  10.0% bad/day   8.8% | N=7: Y  99.2% bad|pub  10.0% bad/day   9.9% | N=21: Y 100.0% bad|pub  10.0% bad/day  10.0% | N=50: Y 100.0% bad|pub  10.0% bad/day  10.0% | N=200: Y 100.0% bad|pub  10.0% bad/day  10.0%
q=0.5  t=0.9 f=0.2  | N=1: Y  55.0% bad|pub  18.2% bad/day  10.0% | N=3: Y  90.9% bad|pub  18.2% bad/day  16.5% | N=7: Y  99.6% bad|pub  18.2% bad/day  18.1% | N=21: Y 100.0% bad|pub  18.2% bad/day  18.2% | N=50: Y 100.0% bad|pub  18.2% bad/day  18.2% | N=200: Y 100.0% bad|pub  18.2% bad/day  18.2%
q=0.8  t=0.9 f=0.02 | N=1: Y  72.4% bad|pub   0.6% bad/day   0.4% | N=3: Y  97.9% bad|pub   0.6% bad/day   0.5% | N=7: Y 100.0% bad|pub   0.6% bad/day   0.6% | N=21: Y 100.0% bad|pub   0.6% bad/day   0.6% | N=50: Y 100.0% bad|pub   0.6% bad/day   0.6% | N=200: Y 100.0% bad|pub   0.6% bad/day   0.6%
q=0.8  t=0.9 f=0.05 | N=1: Y  73.0% bad|pub   1.4% bad/day   1.0% | N=3: Y  98.0% bad|pub   1.4% bad/day   1.3% | N=7: Y 100.0% bad|pub   1.4% bad/day   1.4% | N=21: Y 100.0% bad|pub   1.4% bad/day   1.4% | N=50: Y 100.0% bad|pub   1.4% bad/day   1.4% | N=200: Y 100.0% bad|pub   1.4% bad/day   1.4%
q=0.8  t=0.9 f=0.1  | N=1: Y  74.0% bad|pub   2.7% bad/day   2.0% | N=3: Y  98.2% bad|pub   2.7% bad/day   2.7% | N=7: Y 100.0% bad|pub   2.7% bad/day   2.7% | N=21: Y 100.0% bad|pub   2.7% bad/day   2.7% | N=50: Y 100.0% bad|pub   2.7% bad/day   2.7% | N=200: Y 100.0% bad|pub   2.7% bad/day   2.7%
q=0.8  t=0.9 f=0.2  | N=1: Y  76.0% bad|pub   5.3% bad/day   4.0% | N=3: Y  98.6% bad|pub   5.3% bad/day   5.2% | N=7: Y 100.0% bad|pub   5.3% bad/day   5.3% | N=21: Y 100.0% bad|pub   5.3% bad/day   5.3% | N=50: Y 100.0% bad|pub   5.3% bad/day   5.3% | N=200: Y 100.0% bad|pub   5.3% bad/day   5.3%

== A0. Unfixable report-day (q=0, e.g. 005930 required topics with no data): every publication is bad ==
f=0.01 N=1: P(bad published)   1.0%  N=3: P(bad published)   3.0%  N=7: P(bad published)   6.8%  N=21: P(bad published)  19.0%  N=50: P(bad published)  39.5%  N=200: P(bad published)  86.6%
f=0.02 N=1: P(bad published)   2.0%  N=3: P(bad published)   5.9%  N=7: P(bad published)  13.2%  N=21: P(bad published)  34.6%  N=50: P(bad published)  63.6%  N=200: P(bad published)  98.2%
f=0.05 N=1: P(bad published)   5.0%  N=3: P(bad published)  14.3%  N=7: P(bad published)  30.2%  N=21: P(bad published)  65.9%  N=50: P(bad published)  92.3%  N=200: P(bad published) 100.0%
f=0.1  N=1: P(bad published)  10.0%  N=3: P(bad published)  27.1%  N=7: P(bad published)  52.2%  N=21: P(bad published)  89.1%  N=50: P(bad published)  99.5%  N=200: P(bad published) 100.0%

== B. Mixed days: u = share of report-days that are unfixable (q=0); fixable days q=0.5, t=0.9 ==
u=0.1  f=0.02 N=1: Y  41.6% bad|pub   2.6%  N=3: Y  76.4% bad|pub   2.9%  N=7: Y  90.1% bad|pub   3.6%  N=21: Y  93.5% bad|pub   5.8%  N=50: Y  96.4% bad|pub   8.6%  N=200: Y  99.8% bad|pub  11.8%
u=0.1  f=0.05 N=1: Y  43.3% bad|pub   6.4%  N=3: Y  78.4% bad|pub   7.0%  N=7: Y  92.0% bad|pub   8.4%  N=21: Y  96.6% bad|pub  11.7%  N=50: Y  99.2% bad|pub  14.1%  N=200: Y 100.0% bad|pub  14.7%
u=0.1  f=0.1  N=1: Y  46.0% bad|pub  12.0%  N=3: Y  81.5% bad|pub  13.0%  N=7: Y  94.5% bad|pub  15.0%  N=21: Y  98.9% bad|pub  18.1%  N=50: Y  99.9% bad|pub  19.0%  N=200: Y 100.0% bad|pub  19.0%
u=0.25 f=0.02 N=1: Y  35.0% bad|pub   3.6%  N=3: Y  64.7% bad|pub   4.4%  N=7: Y  77.3% bad|pub   6.3%  N=21: Y  83.6% bad|pub  12.3%  N=50: Y  90.9% bad|pub  19.3%  N=200: Y  99.6% bad|pub  26.3%
u=0.25 f=0.05 N=1: Y  36.9% bad|pub   8.5%  N=3: Y  67.7% bad|pub  10.3%  N=7: Y  81.7% bad|pub  14.0%  N=21: Y  91.5% bad|pub  22.3%  N=50: Y  98.1% bad|pub  27.6%  N=200: Y 100.0% bad|pub  28.9%
u=0.25 f=0.1  N=1: Y  40.0% bad|pub  15.6%  N=3: Y  72.4% bad|pub  18.4%  N=7: Y  87.5% bad|pub  23.4%  N=21: Y  97.3% bad|pub  30.6%  N=50: Y  99.9% bad|pub  32.4%  N=200: Y 100.0% bad|pub  32.5%
u=0.5  f=0.02 N=1: Y  24.0% bad|pub   6.3%  N=3: Y  45.1% bad|pub   8.6%  N=7: Y  55.9% bad|pub  13.7%  N=21: Y  67.3% bad|pub  27.3%  N=50: Y  81.8% bad|pub  40.2%  N=200: Y  99.1% bad|pub  50.7%
u=0.5  f=0.05 N=1: Y  26.3% bad|pub  14.3%  N=3: Y  49.9% bad|pub  18.8%  N=7: Y  64.5% bad|pub  27.4%  N=21: Y  83.0% bad|pub  42.9%  N=50: Y  96.2% bad|pub  50.7%  N=200: Y 100.0% bad|pub  52.6%
u=0.5  f=0.1  N=1: Y  30.0% bad|pub  25.0%  N=3: Y  57.3% bad|pub  31.3%  N=7: Y  75.7% bad|pub  41.0%  N=21: Y  94.5% bad|pub  52.4%  N=50: Y  99.7% bad|pub  54.9%  N=200: Y 100.0% bad|pub  55.0%

== D. Illustrative: writer adapts to judge objections (bad drafts' pass rate x g per rewrite), q=0.2 t=0.9 f=0.05 ==
g=1.0  N=1: Y  22.0% bad|pub  18.2%  N=3: Y  52.5% bad|pub  18.2%  N=7: Y  82.4% bad|pub  18.2%  N=21: Y  99.5% bad|pub  18.2%  N=50: Y 100.0% bad|pub  18.2%  N=200: Y 100.0% bad|pub  18.2%
g=1.2  N=1: Y  22.0% bad|pub  18.2%  N=3: Y  54.1% bad|pub  20.7%  N=7: Y  87.2% bad|pub  25.2%  N=21: Y 100.0% bad|pub  28.6%  N=50: Y 100.0% bad|pub  28.6%  N=200: Y 100.0% bad|pub  28.6%
g=1.5  N=1: Y  22.0% bad|pub  18.2%  N=3: Y  56.7% bad|pub  24.7%  N=7: Y  96.6% bad|pub  37.0%  N=21: Y 100.0% bad|pub  38.5%  N=50: Y 100.0% bad|pub  38.5%  N=200: Y 100.0% bad|pub  38.5%

== Monte Carlo check of A (200,000 report-days each, seed 7) ==
q=0.2 t=0.9 f=0.05 N=7: MC yield  82.5% vs formula  82.4%; MC bad|pub  18.2% vs formula  18.2%
q=0.2 t=0.9 f=0.05 N=50: MC yield 100.0% vs formula 100.0%; MC bad|pub  18.1% vs formula  18.2%
q=0.0 t=0.9 f=0.05 N=21: MC yield  66.0% vs formula  65.9%; MC bad|pub 100.0% vs formula 100.0%
q=0.5 t=0.9 f=0.1 N=3: MC yield  87.5% vs formula  87.5%; MC bad|pub  10.0% vs formula  10.0%

== Measured history: 005930.KS, 8 pipeline runs x 7 drafts = 56 drafts, 0 passed ==
if per-draft pass prob were 0.01: P(0 of 56) = 0.5696
if per-draft pass prob were 0.03: P(0 of 56) = 0.1816
if per-draft pass prob were 0.05: P(0 of 56) = 0.0566
if per-draft pass prob were 0.1: P(0 of 56) = 0.0027
rule-of-three 95% upper bound on per-draft pass prob (assumes independent drafts): 3/56 = 0.0536
run 2 editor: 5 PASS of 47 calls = 0.106 ; run 1 editor: 0 of 51 (date bug, systematic)

== E. Mixed days: P(published draft is bad | it passed on attempt k)  (q=0.5 on fixable days, t=0.9) ==
u=0.1  f=0.02 k=1:   2.6%  k=2:   3.0%  k=3:   3.7%  k=5:   7.0%  k=7:  16.6%  k=10:  51.8%  k=21:  99.9%
u=0.1  f=0.05 k=1:   6.4%  k=2:   7.2%  k=3:   8.8%  k=5:  15.8%  k=7:  32.8%  k=10:  72.4%  k=21:  99.9%
u=0.1  f=0.1  k=1:  12.0%  k=2:  13.5%  k=3:  16.0%  k=5:  27.0%  k=7:  48.7%  k=10:  83.4%  k=21: 100.0%
u=0.25 f=0.02 k=1:   3.6%  k=2:   4.7%  k=3:   6.6%  k=5:  15.5%  k=7:  35.5%  k=10:  76.1%  k=21: 100.0%
u=0.25 f=0.05 k=1:   8.5%  k=2:  10.9%  k=3:  15.0%  k=5:  31.2%  k=7:  57.6%  k=10:  88.6%  k=21: 100.0%
u=0.25 f=0.1  k=1:  15.6%  k=2:  19.6%  k=3:  26.0%  k=5:  47.1%  k=7:  72.5%  k=10:  93.7%  k=21: 100.0%
u=0.5  f=0.02 k=1:   6.2%  k=2:   9.3%  k=3:  14.4%  k=5:  33.5%  k=7:  61.7%  k=10:  90.5%  k=21: 100.0%
u=0.5  f=0.05 k=1:  14.3%  k=2:  20.4%  k=3:  29.5%  k=5:  55.5%  k=7:  79.8%  k=10:  95.9%  k=21: 100.0%
u=0.5  f=0.1  k=1:  25.0%  k=2:  33.8%  k=3:  45.4%  k=5:  71.0%  k=7:  88.5%  k=10:  97.8%  k=21: 100.0%
```
