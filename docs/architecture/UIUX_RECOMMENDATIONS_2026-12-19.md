# UI/UX 개선 추천안 (2026-12-19)

목적: AI 투자 리포트 웹앱의 화면을 금융 서비스 레퍼런스에 비추어 점검하고, 현재 스택(React + Vite + Tailwind + Zustand, recharts 설치됨) 안에서 고칠 수 있는 추천안을 정리한다.

범위와 전제
- 새 디자인 시스템이나 라우팅 프레임워크를 들이지 않는다.
- 리포트는 스케줄로만 생성된다. 사용자 요청은 리포트 생성을 트리거하지 않는다(`AGENTS.md` 14절).
- 플랜은 FREE · PLUS · PRO다. 리포트는 PLUS 이상, 챗봇은 PRO 전용이다. 챗봇 AI 답변 일일 한도는 30회로 정해질 예정이다.
- `예시 데이터` 배지 · `기준 시각` · 리포트 품질 상태(`sanitized_unreviewed` 등) · 신고 사유 · 신고 누적 소프트 숨김은 계획 단계다.
- 이 문서는 추천만 담는다. 코드는 바꾸지 않았다.

표기
- `[검증]` 출처 페이지에서 직접 확인했다.
- `[추정]` 검색 요약이나 2차 자료로만 확인했거나, 출처에서 확인하지 못했다.
- 파일 경로는 `frontend/src/` 기준이다.

---

## 1. 현재 화면 요약

### 1.1 라우트 (`App.jsx:76-88`)

| 경로 | 화면 | 비고 |
|---|---|---|
| `/` | Home | 주요 지수 4개 + 글로벌 뉴스 8건 |
| `/category/:type` | CategoryView | 자산 목록 + 즐겨찾기 사이드바 |
| `/market/:ticker` | MarketSnapshot | 지수 시세 1개 + 대시보드 링크 |
| `/detail/:ticker` | AssetDetail | 시세 · 최신 뉴스 · AI 리포트 · 토론방 |
| `/login` | Login | Google 로그인만 |
| `/pricing` | Pricing | 플랜 3개 카드 |
| `/mypage`, `/settings/notifications` | MyPage | 두 경로 모두 MyPage를 연다 |
| `/billing/*` | 결제 결과 · Toss 인증 | |

### 1.2 화면별 내용과 마찰 지점

**Home (`pages/Home.jsx`)**
- 지수 카드 4개와 글로벌 뉴스 8건을 보여준다.
- 로딩 문구가 영어다. `Loading market data...` (`Home.jsx:59`).
- 시세 요청이 실패하면 콘솔에만 남기고 빈 화면을 그린다. 오류 안내와 재시도가 없다 (`Home.jsx:42-44`).
- 데이터가 없는 카드는 조용히 사라진다 (`Home.jsx:69`). 사용자는 왜 3개만 보이는지 모른다.
- 기준 시각, 데이터 출처, 예시 데이터 여부가 없다 (`Home.jsx:79-90`).
- 로그인 사용자의 즐겨찾기나 최근 리포트가 홈에 없다. 홈이 유료 가치(리포트)로 이어지는 입구가 없다.

**CategoryView (`pages/CategoryView.jsx`)**
- 시가총액 순 목록과 즐겨찾기 사이드바를 보여준다.
- 행에 가격과 등락만 있다. 추세 스파크라인이나 리포트 유무 표시가 없다 (`CategoryView.jsx:74-92`).
- `components/SparklineChart.jsx` 와 `components/PriceCard.jsx` 는 어디서도 import되지 않는다. 쓰이지 않는 자산이다.
- 로딩 문구가 영어다 (`CategoryView.jsx:42`). 실패 시 빈 목록만 보인다 (`CategoryView.jsx:32-33`).

**MarketSnapshot (`pages/MarketSnapshot.jsx`)**
- 지수 1개의 현재가와 카테고리 대시보드 링크만 있다 (`MarketSnapshot.jsx:102-135`).
- 차트, 기준 시각이 없다. 한 번 더 클릭해야 정보가 나오는 중간 페이지다.

**AssetDetail (`pages/AssetDetail.jsx`)**
- 순서는 헤더(이름 · 가격 · 등락 · 즐겨찾기) → 최신 뉴스와 발표 → AI 리포트 → 종목 토론방이다.
- 가격 차트가 없다. 백엔드 시세 payload에는 `history_prices` 가 있다(`backend/app/services/market_service.py:117`, `:152`). 브리프의 "price chart"는 현재 코드에 없다.
- 시세에 기준 시각과 출처가 없다 (`AssetDetail.jsx:336-347`). 뉴스 블록에는 `기준 …` 이 있다 (`AssetDetail.jsx:391`). 두 블록의 신뢰 표시 수준이 다르다.
- 뉴스 상태가 원문 문자열로 노출될 수 있다. `fresh` 만 `갱신됨` 으로 바뀌고 나머지는 그대로 나온다 (`AssetDetail.jsx:324`).
- 페이지 최상위 로딩이 텍스트 한 줄이다 (`AssetDetail.jsx:278-280`). 시세를 못 찾으면 페이지 전체가 막힌다 (`AssetDetail.jsx:282-284`). 뉴스와 토론방은 시세 없이도 보여줄 수 있다.
- 잠긴 리포트는 빈 상태 카드를 블러 처리한다 (`AssetDetail.jsx:448-449`). 비구독자는 리포트가 어떤 모양인지 볼 수 없다. 블러 아래 내용이 "리포트 없음" 문구다.
- 리포트 404를 "예약 생성 대기"로 바꾼다 (`AssetDetail.jsx:122-132`). 500 등 다른 오류는 `report=null` 이 되어 "리포트 없음"과 구분되지 않는다 (`AssetDetail.jsx:136-139`).

**ReportCard (`components/ReportCard.jsx`)**
- 상태 4개를 그린다. 로딩, 없음, 예약 대기, 차단, 정상.
- 사용자 문구가 영어다. `No stored AI report…`, `Report unavailable`, `AI Research Report` (`ReportCard.jsx:25-26`, `:43-46`, `:56`, `:76`).
- 내부 구현 문구가 그대로 노출된다. "It does not trigger a fresh LLM generation" (`ReportCard.jsx:45`). 사용자는 LLM 호출 여부보다 "언제 볼 수 있나"가 궁금하다.
- 정상 리포트에 생성 시각이 없다. `AIReportResponse.created_at` 은 이미 응답에 있다(`backend/app/schemas.py:195`). 화면에서 쓰지 않는다.
- 품질 상태와 무관하게 초록 `Complete` 배지를 붙인다 (`ReportCard.jsx:78-80`). `sanitized_unreviewed` 가 들어오면 사용자에게 "검수 완료"로 오해된다.
- `bull_summary` · `bear_summary` 가 응답에 있지만 화면에서 쓰지 않는다 (`ReportCard.jsx:31`). 본문 마크다운 한 덩어리만 보여준다 (`ReportCard.jsx:89-91`).
- 면책 문구와 근거 출처 목록이 없다.

**종목 토론방 (`AssetDetail.jsx:475-631`)**
- 신고 사유를 고르게 하지만 사유를 서버로 보내지 않는다. 요청 본문이 `{}` 다 (`AssetDetail.jsx:262-266`, `:596`).
- 사유 목록이 3개다 (`AssetDetail.jsx:15`). 계획된 4개(스팸, 욕설, 허위정보, 기타)와 다르다.
- 이미 신고한 댓글이면 서버가 `already_reported` 를 준다(`backend/app/api/community.py:246-252`). 화면은 항상 "신고가 접수되었습니다."를 띄운다 (`AssetDetail.jsx:268`).
- 좋아요 하트가 항상 비어 있다 (`AssetDetail.jsx:621`, `fill="none"`). 내가 눌렀는지 알 수 없다. 낙관적 갱신 없이 목록 전체를 다시 불러온다 (`AssetDetail.jsx:173-174`).
- 정렬(최신 · 인기)과 페이지네이션이 없다 (`AssetDetail.jsx:513-517`).
- 작성 입력이 한 줄 `input` 이다 (`AssetDetail.jsx:480-493`). 글자 수 제한 안내가 없다.
- 삭제 확인이 `window.confirm` 이다 (`AssetDetail.jsx:236`).
- 숨김된 댓글을 표시할 자리가 없다. 현재 백엔드는 임계치 도달 시 삭제 경로를 탄다(`community.py:259`). 소프트 숨김으로 바뀌면 UI 자리가 필요하다.

**챗봇 (`components/ChatbotLauncher.jsx`, `ChatbotPanel.jsx`, `ChatMessageList.jsx`, `store/chatStore.js`)**
- PRO가 아니면 런처 자체가 렌더되지 않는다 (`App.jsx:94`). FREE · PLUS 사용자는 챗봇이 있다는 사실을 모른다.
- 패널 제목이 `Project Finance 챗봇` 이다 (`ChatbotPanel.jsx:31`). 헤더 브랜드는 `AI Invest` 다 (`Header.jsx:28`).
- 남은 답변 횟수(일일 30회) 표시가 없다.
- 답변의 `cards` 는 클릭할 수 없는 칩이다 (`ChatMessageList.jsx:21-28`). 근거 출처 링크가 없다.
- 면책은 작은 회색 글씨다 (`ChatMessageList.jsx:40`).
- 대화는 새로고침하면 사라진다 (`chatStore.js:47-50` 주석). 사용자에게 알리지 않는다.

**MyPage (`pages/MyPage.jsx`)**
- 프로필(닉네임) · 수신 동의(Telegram, Gmail) · 즐겨찾기 자산 3블록이다.
- 구독 관리 블록이 없다. 현재 플랜, 다음 결제일, 해지 예약 상태를 볼 곳이 없다. 스토어에는 `currentPeriodEnd`, `cancelAtPeriodEnd` 가 있다(`store/subscriptionStore.js:40-42`).
- 알림 종류 설정이 화면에 없다. `price_change_enabled`, `news_enabled`, `report_enabled`, `daily_digest_enabled`, `price_change_threshold_percent`, `quiet_hours_*` 기본값은 선언돼 있다 (`MyPage.jsx:12-23`). UI는 채널 토글 2개만 그린다 (`MyPage.jsx:412-497`).
- `pages/NotificationsSettings.jsx` 는 이 설정과 알림 이력을 다루지만 어느 라우트에도 연결되지 않았다. `/settings/notifications` 는 MyPage를 연다 (`App.jsx:84`).
- 체크박스가 즉시 저장된다 (`MyPage.jsx:192-203`). 저장 결과는 페이지 상단 한 줄 `statusMessage` 로만 나온다. 토글 옆 피드백이 없다.
- Telegram 연결은 사용자가 숫자 `chat_id` 를 직접 입력해야 한다 (`MyPage.jsx:446-447`). 일반 사용자에게 어려운 단계다.
- 즐겨찾기 제거 버튼이 소문자 `x` 텍스트다 (`MyPage.jsx:620`).

**Pricing (`pages/Pricing.jsx`)**
- 카드 3개에 "AI 리포트 이용 가능/불가", "챗봇 이용 가능/불가" 두 줄만 있다 (`Pricing.jsx:134-137`).
- 상단 설명이 구현 규칙이다. "결제 상태 변경이 새 리포트 생성을 트리거하지 않습니다" (`Pricing.jsx:109-111`).
- 비로그인 사용자가 구독 버튼을 누르면 토스트만 뜬다 (`Pricing.jsx:66-68`). 로그인으로 보내고 돌아오는 흐름이 없다.
- 알림 채널(PLUS 이상), 챗봇 일일 한도, 리포트 대상 자산 범위가 비교표에 없다.
- 추천 플랜 강조, 해지 조건 안내가 없다.

**Login (`pages/Login.jsx`)**
- Google 버튼만 있다. 로그인하면 무엇을 얻는지 안내가 없다 (`Login.jsx:146-147`).

**공통**
- 로딩이 거의 전부 텍스트 한 줄이다. 스켈레톤은 쓰지 않는 `PriceCard` 에만 있다 (`PriceCard.jsx:6-15`).
- 오류는 대부분 `console.error` 로 끝난다. 사용자 재시도 경로가 없다.
- 영어와 한국어 문구가 섞여 있다.

---

## 2. 레퍼런스 패턴

| 사이트 | 화면 | 패턴 | 우리 문제와의 연결 | 출처 URL |
|---|---|---|---|---|
| 토스증권 | AI 기능 전반 | AI 답변과 함께 원문과 판단 근거를 확인하는 구조를 지향한다. 매수·매도를 권하지 않는다. 전문 인력 검수(휴먼 인 더 루프)를 거친다. `[검증]` | 리포트 근거 출처 노출, 투자 권유 배제 문구, 품질 상태 표시 | https://byline.network/2026/12/1130-6/ |
| 토스증권 | 시장 탭 | 매시간 갱신되는 'AI 시장 요약'을 둔다. `[검증]` | 홈에 리포트 요약 진입점 두기. 단, 우리는 사용자 요청 생성 금지이므로 스케줄 결과만 노출 | https://byline.network/2026/12/1130-6/ |
| 토스증권 | 종목 상세 · AI 시그널 | 최근 한 달 주요 주가 변동과 원인을 타임라인으로 시간순 나열한다. 관심 자산 가격 변동 시 푸시에 등락률과 AI 원인을 담고, 알림에서 상세로 이동한다. `[검증]` | 뉴스 블록을 시간순 타임라인으로. 알림에서 상세 화면으로 딥링크 | https://core.asiae.co.kr/article/2026112509362071491 |
| 토스증권 | 커뮤니티 | 작성 후 AI 자동 검수로 추천 제외나 숨김을 적용한다. 금지어는 작성을 막지 않고 해당 표현만 마스킹한다. 숨김 시 제재 여부를 안내하고 이의제기 절차를 둔다. `[검증]` | 신고 누적 소프트 숨김 UI, 숨김 사유 안내, 이의제기 경로 | https://core.asiae.co.kr/article/2026110409125378072 |
| 토스증권 | 종목 상세 화면 배치 | 가격·차트 아래 커뮤니티 · 뉴스 탭으로 나누는 구성 `[추정]` 출처에서 레이아웃은 확인하지 못했다 | AssetDetail 섹션 순서 · 탭 구분 | (확인 못 함) |
| 네이버페이 증권 | 종목토론방 | 클린봇 모니터링을 통과한 게시물 5개를 '핫글'로 상단 노출한다. 프로필 · 팔로우 · 인플루언서 배지가 있다. 종목별 뉴스 계정이 시세 변동 · 공시 · 리포트를 게시한다. 신고된 프로필은 검토 후 초기화한다. `[검증]` | 토론방 상단 인기글, 정렬, 시스템 게시물(리포트 갱신 알림)을 토론 흐름에 섞기 | https://economist.co.kr/article/view/ecn202507040045 |
| 네이버페이 증권 | 종목토론방 운영 | 실명 인증, 하루 30건 게시글 제한 `[추정]` 검색 요약에서만 확인 | 작성 제한 안내 문구 | https://news.tf.co.kr/read/ogmeta/2097547.htm |
| Yahoo Finance | 시세 요약 | 가격 아래에 날짜 · 시각 · 거래량 · 변동을 둔다. 실시간이면 가격 뒤 배경이 빨강/초록으로 깜빡인다. 모든 시장이 실시간은 아니다. `[검증]` | 가격 바로 아래 `기준 시각` 한 줄 | https://help.yahoo.com/kb/SLN2320.html |
| Yahoo Finance | 데이터 제공자 | 거래소별 지연 시간과 데이터 제공자를 별도 도움말 표로 공개한다. `[검증]`(검색 요약) | 데이터 출처 · 지연 안내 페이지 또는 툴팁 | https://help.yahoo.com/kb/finance/SLN2310.html |
| Yahoo Finance | 시세 페이지 구조 | Summary · Chart · Conversations · Statistics · Analysis 등 탭으로 나눈다. 대화(Conversations)는 별도 탭이다. `[검증]` | AssetDetail을 한 페이지 스크롤에서 앵커 탭으로 정리 | https://help.yahoo.com/kb/finance/SLN2303.html |
| Google Finance (Yahoo AI 요약 대체) | AI Overview | 최근 성과와 시장 심리 AI 요약, Bullish/Bearish 관점 비교, 후속 질문 패널. "AI can make mistakes. Always independently verify financial data" 면책. `[검증]` | 리포트 bull/bear 분리 표시, 짧고 분명한 AI 면책 | https://support.google.com/websearch/answer/16490185 |
| Seeking Alpha | 종목 페이지 Quant | 다섯 팩터에 A+~F 등급, 종합은 Strong Buy~Strong Sell과 1.0~5.0 점수. 섹터 대비. 하루 한 번 장 시작 전 갱신. 오른쪽 컬럼 'Ratings Summary' 박스. 유료 구독자에게 표시. `[검증]` | 리포트 상단 요약 박스와 "갱신 주기" 명시. 등급 자체는 투자 권유 문제로 차용하지 않는다(5절) | https://help.seekingalpha.com/premium/quant-ratings-and-factor-grades-faq |
| Seeking Alpha | 페이월 | 무료 사용자는 월간 읽기 한도가 있고, 한도에 닿으면 Premium 구독 안내가 뜬다. `[검증]`(검색 요약) 비구독자에게 Quant 박스가 어떻게 보이는지는 확인 못 함 `[추정]` | 리포트 일부(요약)를 보여주고 본문만 잠그는 미리보기 페이월 | https://help.seekingalpha.com/can-i-access-seeking-alphas-content-without-a-subscription |
| Morningstar | 애널리스트 리포트 | 별점은 해자 · 공정가치 · 불확실성 · 시장가격 4요소로 만든다. 불확실성 등급은 공정가치 주변을 얼마나 좁게 묶을 수 있는지를 뜻한다. 불확실성이 높을수록 더 큰 안전마진을 요구한다. `[검증]`(검색 요약, 원문 403) | 리포트에 "확신도/불확실성" 라벨을 숫자 대신 언어로 붙이는 방식 | https://www.morningstar.com/investing-terms/fair-value-uncertainty |
| Morningstar | 정량 리포트 | 애널리스트 리포트와 별도로 통계 모델 기반 Quantitative 등급과 정량 불확실성을 따로 표기한다. `[검증]`(검색 요약) | "자동 생성 · 자동 검사만 통과" 리포트를 사람 검수 리포트와 시각적으로 구분 | https://advisor.morningstar.com/Enterprise/VTC/QERFAQExternal.pdf |
| TradingView | 아이디어 피드 · 하우스 룰 | 아이디어에는 근거가 있어야 한다. 위반은 댓글로 다투지 말고 신고 기능으로 모더레이터에 넘긴다. 게시자는 투자 조언이 아님을 보증한다. 광고 · 외부 링크 금지. `[검증]` | 토론방 작성 가이드 한 줄, 신고 유도 문구 | https://www.tradingview.com/house-rules/ |
| TradingView | 아이디어 게시 | 게시 시 차트 스냅샷이 미리보기 이미지가 된다. 위반 아이디어는 숨겨진다. `[추정]`(지역 페이지 · 2차 자료) | 해당 없음(차트 첨부 기능은 범위 밖) | https://www.tradingview.com/support/solutions/43000591338-publishing-and-updating-ideas/ |
| Finviz | 시세 · 지도 | 무료 등급 시세 지연을 배너로 명시한다(주식 1분, 선물·옵션 15분). 유료(Elite)는 실시간. `[추정]` 출처 간 수치가 다르다 | 예시 데이터/지연 데이터 배지를 숨기지 않고 명시 | https://finviz.com/knowledge-base/learn-reference/data-sources-calculations/real-time-vs-delayed |
| Koyfin | 워치리스트 | 워치리스트 열을 사용자가 고르고, 그룹·요약 행을 둔다. 열 선택은 자동 저장된다. `[검증]`(검색 요약) | 카테고리 목록에 스파크라인 · 리포트 유무 열 추가. 열 커스터마이즈는 과함(5절) | https://www.koyfin.com/help/mywatchlists |
| Robinhood | 알림 설정 | 푸시 알림을 종류별(주식 가격 변동, 옵션, 암호화폐, 투자자 업데이트, 주문 상태)로 나눈다. 가격 변동 임계치는 5%(기본)·10%. 워치리스트 가격 알림은 기본 꺼짐. 암호화폐 알림은 코인당 시간당 1회를 넘지 않는다. 푸시 전달은 보장하지 않는다고 안내한다. `[검증]` | 알림을 "종류 × 채널" 두 축으로. 임계치는 프리셋 선택지. 빈도 상한 안내 | https://robinhood.com/us/en/support/articles/updating-your-notification-settings , https://robinhood.com/us/en/support/articles/price-alerts |
| Robinhood | 온보딩 | 확인하지 못했다 `[추정]` | 사용하지 않음 | (확인 못 함) |
| Perplexity Finance | 종목 페이지 · AI 답변 | Overview에 이벤트 타임라인과 bull/bear 케이스. AI 답변은 사실 주장 끝에 출처를 단다. 가이드 작성자 테스트에서 일부 출처가 오래된 것이었다. `[추정]`(3자 가이드) | 리포트·챗봇 문장별 출처 번호, 출처 날짜 표시로 오래된 근거를 드러내기 | https://app.therundown.ai/guides/conduct-better-stock-research-with-perplexity-finances-free-features |
| Perplexity (API) | Finance Search | 인라인 인용으로 어떤 출처가 어떤 수치를 만들었는지 보여준다. `[추정]`(검색 요약) | 리포트 수치 옆 출처 각주 | https://hub-prod.perplexity.ai/hub/blog/introducing-finance-search-in-the-agent-api |

---

## 3. 추천안

각 항목 형식: 무엇을 바꾸나 / 왜(레퍼런스) / 노력(S·M·L) / 파일 / 백엔드 변경.

### 3.1 Home

**H1. 지수 카드에 기준 시각 · 예시 데이터 배지**
- 무엇: 각 카드 가격 아래에 `기준 12-19 15:30` 한 줄. 예시 데이터면 `예시 데이터` 회색 배지.
- 왜: Yahoo는 가격 바로 아래에 날짜·시각을 둔다. Finviz는 지연을 배너로 명시한다.
- 노력: S (필드가 있으면). 공통 컴포넌트 `components/DataFreshness.jsx` 하나로 Home · CategoryView · AssetDetail · MarketSnapshot에 재사용.
- 파일: `pages/Home.jsx`, 신규 `components/DataFreshness.jsx`, `utils/formatters.js`
- 백엔드: 예. `/api/market/prices` 항목에 `as_of`, `is_demo`(또는 `provider_meta.freshness`) 노출 확인 필요. 모의 payload에는 `provider_meta.freshness: "mock"` 이 이미 있다(`backend/app/services/demo_market_data.py:127-132`).

**H2. 로그인 사용자용 "내 관심 자산" 줄**
- 무엇: 즐겨찾기 자산을 가로 칩으로 보여준다. 각 칩에 등락과 "리포트 있음" 점.
- 왜: 토스증권은 관심 자산 가격 변동 알림에서 상세로 바로 이어 준다. 홈에서 관심 자산 → 상세 → 리포트로 가는 길을 짧게 한다.
- 노력: S
- 파일: `pages/Home.jsx`, `store/favoriteStore.js`(읽기만)
- 백엔드: 아니오(리포트 유무 점은 선택. 넣으려면 예).

**H3. 실패 · 빈 상태 명시**
- 무엇: 시세 실패 시 "시세를 불러오지 못했습니다" + 다시 시도 버튼. 빠진 지수 카드는 숨기지 말고 "데이터 없음" 카드로 둔다.
- 왜: Yahoo는 실시간 여부를 가격 옆에서 알려 준다. 데이터 상태를 숨기지 않는 것이 신뢰의 기본이다.
- 노력: S
- 파일: `pages/Home.jsx`
- 백엔드: 아니오.

### 3.2 Asset detail

**D1. 가격 차트 추가 (스파크라인 → 기간 선택 라인 차트)**
- 무엇: 헤더 아래에 recharts 라인 차트. 기간은 1개(1개월)로 시작. 이미 있는 `SparklineChart.jsx` 를 확장한다.
- 왜: Yahoo 시세 요약은 썸네일 차트를 기본으로 둔다. Perplexity Overview도 가격 움직임을 먼저 보여준다.
- 노력: M
- 파일: `pages/AssetDetail.jsx`, `components/SparklineChart.jsx`
- 백엔드: 아니오. `history_prices` 가 이미 시세 payload에 있다. 기간 선택을 늘리면 예.

**D2. 섹션 앵커 탭 (개요 · 뉴스 · AI 리포트 · 토론)**
- 무엇: 헤더 아래 sticky 탭 바. 클릭하면 해당 섹션으로 스크롤. 라우트는 바꾸지 않는다.
- 왜: Yahoo 시세 페이지는 Summary · Chart · Conversations · Analysis를 탭으로 나눈다. 지금은 4개 큰 섹션을 끝까지 내려야 토론방이 나온다.
- 노력: S
- 파일: `pages/AssetDetail.jsx`
- 백엔드: 아니오.

**D3. 시세 없음이 페이지 전체를 막지 않게**
- 무엇: 시세가 없으면 헤더만 "시세 데이터 없음"으로 바꾸고 뉴스 · 리포트 · 토론방은 그대로 보여준다.
- 왜: 시세 실패와 리포트 · 커뮤니티는 독립된 데이터다. 한 블록 실패로 전체를 잃는 것은 사용자 손해다.
- 노력: S
- 파일: `pages/AssetDetail.jsx:282-284`
- 백엔드: 아니오.

**D4. 뉴스를 시간순 타임라인으로**
- 무엇: 뉴스와 발표 일정을 날짜 축 하나에 섞어 시간순으로 그린다. `source_status` 는 한국어 라벨 맵으로 바꾼다.
- 왜: 토스증권 'AI 시그널'은 최근 한 달 변동과 원인을 타임라인으로 나열한다. Perplexity Overview도 이벤트 타임라인을 둔다.
- 노력: M
- 파일: `pages/AssetDetail.jsx:372-444`, 신규 `components/NewsTimeline.jsx`
- 백엔드: 아니오.

**D5. "새로고침" 버튼 의미 명확화**
- 무엇: 버튼 라벨을 "뉴스 새로고침"으로 바꾸고, 옆에 "AI 리포트는 정해진 시간에만 갱신됩니다" 툴팁.
- 왜: 리포트 영역 바로 위에 새로고침이 있어 리포트도 다시 만들 수 있다고 오해할 수 있다. 정책(사용자 요청 생성 금지)을 UI가 지켜 준다.
- 노력: S
- 파일: `pages/AssetDetail.jsx:378-386`
- 백엔드: 아니오.

### 3.3 AI report card

**R1. 리포트 헤더에 생성 시각 · 다음 갱신 예정 · 품질 배지**
- 무엇: 제목 옆 `Complete` 배지를 품질 상태별 배지로 교체한다.
  - `pass`(검수 통과) → 초록 "검수 완료"
  - `sanitized_unreviewed` → 회색 "자동 검사만 통과" + 툴팁 "사람 검수 전 리포트입니다"
  - 그 외 → 배지 없음
  - 아래 한 줄: `생성 2026-12-19 06:00 · 다음 갱신 예정 12-20 06:00`
- 왜: Morningstar는 애널리스트 등급과 정량(모델) 등급을 따로 표기한다. 토스증권은 전문 인력 검수를 원칙으로 밝힌다. Seeking Alpha는 "하루 한 번 장 전 갱신"을 명시한다.
- 노력: S (생성 시각, 품질 배지). 다음 갱신 예정은 M.
- 파일: `components/ReportCard.jsx:72-81`
- 백엔드: 생성 시각은 아니오(`created_at` 이 이미 있다). 품질 상태 enum 확정과 `next_scheduled_at` 은 예.

**R2. 본문 위에 강세/약세 요약 두 칸**
- 무엇: `bull_summary` · `bear_summary` 를 본문 위 2열 카드로. 본문은 "전체 리포트 펼치기"로 접는다.
- 왜: Google Finance AI Overview는 Bullish/Bearish 관점을 나란히 비교하게 한다. Perplexity Overview도 bull/bear 케이스를 둔다. 긴 마크다운 앞에 결론을 먼저 준다.
- 노력: S
- 파일: `components/ReportCard.jsx:83-93`
- 백엔드: 아니오. 값이 비어 있으면 칸을 숨긴다.

**R3. 근거 출처 목록과 기준 시점**
- 무엇: 리포트 하단에 "이 리포트가 참고한 자료" 목록. 각 항목은 출처명 · 날짜 · 링크. 본문 문장에 [1] 각주는 2단계로.
- 왜: 토스증권은 원문과 판단 근거를 확인하는 구조를 지향한다. Perplexity는 사실 주장 끝에 출처를 단다. 출처 날짜가 있으면 오래된 근거를 사용자가 직접 걸러낸다.
- 노력: M (목록), L (문장 각주)
- 파일: `components/ReportCard.jsx`
- 백엔드: 예. `metadata.sources` 같은 구조화 필드가 필요하다.

**R4. 상태 문구 한국어화와 사용자 관점 재작성**
- 무엇: 모든 상태 문구를 한국어로. 구현 설명을 사용자 행동 안내로 바꾼다.
  - 없음: "이 자산의 AI 리포트가 아직 없습니다. 리포트는 정해진 일정에 자동으로 만들어집니다."
  - 대기: "오늘 리포트를 준비 중입니다. 다음 갱신: HH:MM" + "알림 받기" 링크(알림 설정의 리포트 알림으로)
  - 차단: "필요한 데이터가 부족해 이번 리포트를 건너뛰었습니다." `blocking_reasons` 는 코드 대신 한국어 라벨.
- 왜: 토스증권의 정확성 우선 원칙과 같은 맥락이다. 사용자에게 필요한 것은 "언제 볼 수 있나"다.
- 노력: S
- 파일: `components/ReportCard.jsx:19-70`
- 백엔드: 아니오(다음 갱신 시각을 넣으려면 예).

**R5. 면책 문구 고정**
- 무엇: 리포트 카드 하단에 한 줄. "AI가 생성한 참고 자료입니다. 투자 권유가 아니며, 수치는 원문으로 확인하세요."
- 왜: Google Finance의 "AI can make mistakes. Always independently verify financial data". 토스증권의 매수·매도 권유 배제 원칙.
- 노력: S
- 파일: `components/ReportCard.jsx`
- 백엔드: 아니오.

**R6. 오류와 "없음" 분리**
- 무엇: 404(대기) · 403(권한) · 그 외 오류를 다른 상태로. 오류에는 다시 시도 버튼.
- 왜: 지금은 500도 "리포트 없음"으로 보인다. 사용자가 원인을 오해한다.
- 노력: S
- 파일: `pages/AssetDetail.jsx:121-139`, `components/ReportCard.jsx`
- 백엔드: 아니오.

### 3.4 Community

**C1. 신고 사유를 서버로 보내고 4개로 맞춘다**
- 무엇: 사유를 스팸/홍보 · 욕설/비방 · 허위 정보 · 기타로. "기타"는 짧은 입력칸. 요청 본문에 `reason` 을 실어 보낸다. `already_reported` 응답이면 "이미 신고한 댓글입니다"로 안내.
- 왜: TradingView는 위반을 신고 기능으로 모더레이터에 넘기라고 안내한다. 사유 없는 신고는 운영자가 판단할 근거가 없다.
- 노력: S (프론트), M (백엔드 포함)
- 파일: `pages/AssetDetail.jsx:15`, `:257-276`, `:588-613`
- 백엔드: 예. `/comments/{id}/report` 가 지금은 본문을 받지 않는다(`backend/app/api/community.py:230-235`).

**C2. 소프트 숨김 표시와 펼쳐 보기**
- 무엇: 숨김 댓글은 "신고가 많아 가려진 댓글입니다 · 보기" 한 줄로 접는다. 작성자 본인에게는 "내 댓글이 가려졌습니다. 이의제기" 링크.
- 왜: 토스증권은 숨김 시 제재 여부를 안내하고 이의제기 절차를 둔다. 조용히 사라지면 작성자는 버그로 느낀다.
- 노력: M
- 파일: `pages/AssetDetail.jsx:517-628`
- 백엔드: 예. 응답에 `is_hidden`, 숨김 사유가 필요하다.

**C3. 좋아요 상태 표시와 낙관적 갱신**
- 무엇: 내가 누른 댓글은 하트를 채운다. 클릭 즉시 숫자를 바꾸고 실패하면 되돌린다.
- 왜: 지금은 하트가 항상 비어 있다(`AssetDetail.jsx:621`). 누른 결과가 보이지 않는다.
- 노력: S
- 파일: `pages/AssetDetail.jsx:169-178`, `:616-623`
- 백엔드: 예. 댓글 응답에 `liked_by_me` 가 필요하다.

**C4. 정렬(최신 · 인기)과 상단 인기 댓글**
- 무엇: 토론방 헤더에 "최신순 | 공감순" 토글. 공감 상위 3개를 상단에 고정.
- 왜: 네이버페이 증권은 클린봇을 통과한 핫글 5개를 상단에 노출한다. 모더레이션을 통과한 글만 올린다는 점이 중요하다(숨김 · 신고 누적 글은 제외).
- 노력: S (클라이언트 정렬), M (서버 페이지네이션)
- 파일: `pages/AssetDetail.jsx:475-631`
- 백엔드: 댓글이 적으면 아니오. 많아지면 예(페이지네이션).

**C5. 작성 가이드 한 줄과 여러 줄 입력**
- 무엇: 입력칸을 `textarea` 로 바꾸고 글자 수 카운터. 입력칸 아래 "근거와 함께 써 주세요. 광고 · 외부 링크 · 매수 권유는 숨김 처리될 수 있습니다."
- 왜: TradingView 하우스 룰은 근거 없는 아이디어 게시를 막고 광고 · 외부 링크를 금지한다.
- 노력: S
- 파일: `pages/AssetDetail.jsx:478-511`
- 백엔드: 아니오.

**C6. 삭제 확인을 인라인으로**
- 무엇: `window.confirm` 대신 버튼 자리에 "정말 삭제? 삭제 | 취소".
- 왜: 브라우저 기본 대화상자는 다크 테마와 어긋나고 모바일에서 거칠다.
- 노력: S
- 파일: `pages/AssetDetail.jsx:234-249`
- 백엔드: 아니오.

### 3.5 Chatbot

**B1. 비PRO에게도 런처를 보이고 잠금 안내**
- 무엇: 런처는 로그인 사용자 모두에게 보인다. PRO가 아니면 패널 대신 "챗봇은 PRO 전용입니다" 카드와 요금제 링크. 비로그인은 계속 숨긴다.
- 왜: Seeking Alpha는 유료 기능 자리를 비워 두지 않고 구독 안내로 채운다. 지금은 기능 존재 자체를 모른다(`App.jsx:94`).
- 노력: S
- 파일: `App.jsx:94`, `components/ChatbotLauncher.jsx`
- 백엔드: 아니오.

**B2. 남은 답변 횟수 표시**
- 무엇: 패널 헤더에 `오늘 남은 AI 답변 27/30`. 0이 되면 입력칸을 잠그고 "내일 00:00(KST)에 초기화됩니다".
- 왜: Robinhood는 알림 빈도 상한(코인당 시간당 1회)을 미리 알린다. 한도는 숨기면 오류로, 보이면 규칙으로 읽힌다.
- 노력: S (프론트), M (백엔드 포함)
- 파일: `components/ChatbotPanel.jsx:29-52`, `store/chatStore.js`
- 백엔드: 예. 응답에 `remaining_today` 와 초기화 시각.

**B3. 답변 출처 링크와 카드 클릭**
- 무엇: `cards` 칩을 해당 자산 상세로 가는 링크로. 리포트를 인용한 답변이면 "출처: {자산} AI 리포트 · 생성 12-19 06:00".
- 왜: Perplexity는 사실 주장 끝에 출처를 단다. 토스증권은 AI 답변에 원문 · 근거를 붙이는 구조를 지향한다.
- 노력: S (칩 링크), M (출처 라인)
- 파일: `components/ChatMessageList.jsx:19-40`
- 백엔드: 출처 라인은 예(`cards` 에 `report_created_at` 등).

**B4. 이름 통일과 휘발성 안내**
- 무엇: 패널 제목을 `AI Invest 챗봇` 으로. 입력칸 아래 "대화는 저장되지 않습니다".
- 왜: 헤더 브랜드와 다르다(`ChatbotPanel.jsx:31` vs `Header.jsx:28`). 새로고침 후 대화가 사라지는 것을 미리 알린다.
- 노력: S
- 파일: `components/ChatbotPanel.jsx`
- 백엔드: 아니오.

**B5. 상황별 추천 질문**
- 무엇: 현재 페이지가 자산 상세면 "이 자산 리포트 요약해 줘", "최근 뉴스 정리해 줘"를 첫 추천으로.
- 왜: Google Finance는 종목 화면에서 후속 질문 패널을 연다. 문맥은 `utils/chatContext.js` 가 이미 만든다.
- 노력: S
- 파일: `components/ChatbotPanel.jsx:7`, `:57-70`
- 백엔드: 아니오.

### 3.6 MyPage settings / toggles

**M1. 구독 관리 블록 추가**
- 무엇: 맨 위에 현재 플랜 · 다음 결제일 · 해지 예약 상태 · "요금제 변경" 링크.
- 왜: 구독 상태가 어디에도 보이지 않는다. 스토어에 `currentPeriodEnd`, `cancelAtPeriodEnd` 가 이미 있다.
- 노력: S (표시), M (해지 버튼)
- 파일: `pages/MyPage.jsx`, `store/subscriptionStore.js`(읽기만)
- 백엔드: 표시는 아니오. 해지 · 재개 버튼은 기존 API 확인 필요.

**M2. 알림을 "종류 × 채널" 표로**
- 무엇: 행은 가격 변동 · 뉴스 · 리포트 갱신 · 일일 요약. 열은 앱 내 · Telegram · 이메일. 가격 변동 행에 임계치 프리셋(3% · 5% · 10%). 방해 금지 시간 한 줄.
- 왜: Robinhood는 알림을 종류별로 나누고 임계치를 프리셋(5%, 10%)으로 준다. 지금은 채널만 있고 종류 설정이 화면에 없다. 설정값과 `NotificationsSettings.jsx` 로직은 이미 있다.
- 노력: M
- 파일: `pages/MyPage.jsx:389-553`, `pages/NotificationsSettings.jsx`(흡수 후 삭제 후보)
- 백엔드: 아니오. 현재 preference 필드가 모두 있다(`MyPage.jsx:12-23`). 종류×채널 개별 조합을 원하면 예.

**M3. 토글 옆 즉시 피드백**
- 무엇: 저장 중 스피너, 성공 체크, 실패 시 토글 되돌림과 행 옆 오류. 상단 `statusMessage` 는 연결 · 해제 같은 큰 동작에만.
- 왜: 지금은 낙관적으로 바꾼 뒤 실패해도 토글이 되돌아가지 않는다(`MyPage.jsx:192-203`). 사용자는 저장됐다고 믿는다.
- 노력: S
- 파일: `pages/MyPage.jsx:192-203`, `:412-497`
- 백엔드: 아니오.

**M4. Telegram 연결을 딥링크로**
- 무엇: `chat_id` 입력 대신 "Telegram에서 열기" 버튼(`t.me/<봇>?start=<일회용 토큰>`). 봇이 토큰을 받아 계정과 묶는다.
- 왜: 숫자 `chat_id` 를 아는 사용자는 드물다(`MyPage.jsx:446-447`). 연결 단계의 이탈 지점이다.
- 노력: L
- 파일: `pages/MyPage.jsx:445-480`
- 백엔드: 예. 봇 `/start` 페이로드 처리와 토큰 발급.

**M5. 알림 이력 보기**
- 무엇: "최근 받은 알림 20개" 접이식 목록. 실패한 발송은 사유 표시.
- 왜: Robinhood는 푸시 전달을 보장하지 않는다고 안내한다. 사용자가 "왜 못 받았나"를 스스로 확인할 곳이 있어야 한다. API(`/api/notifications/history`)는 이미 있다.
- 노력: S
- 파일: `pages/MyPage.jsx`, `pages/NotificationsSettings.jsx` 로직 재사용
- 백엔드: 아니오.

### 3.7 Pricing / paywall

**P1. 리포트 미리보기 페이월**
- 무엇: 잠긴 사용자에게 리포트 헤더(생성 시각 · 품질 배지)와 강세/약세 요약 첫 줄을 보여주고, 본문만 잠근다. 블러 대상은 "리포트 없음" 카드가 아니라 실제 리포트 모양의 고정 샘플이다.
- 왜: Seeking Alpha는 무료 사용자에게 읽기 한도까지 보여준 뒤 구독 안내를 띄운다. 지금 블러 아래는 빈 상태 문구라(`AssetDetail.jsx:448-449`) 무엇을 사는지 보이지 않는다.
- 노력: M
- 파일: `pages/AssetDetail.jsx:446-473`, `components/Paywall.jsx`, `components/ReportCard.jsx`
- 백엔드: 실제 요약 일부를 노출하려면 예(미리보기 필드). 고정 샘플이면 아니오.

**P2. 플랜 비교표 확장**
- 무엇: 행을 AI 리포트 · 외부 알림(Telegram/이메일) · 챗봇 · 챗봇 일일 한도(30회) · 리포트 갱신 주기로. 체크/대시로 표시. PLUS에 "추천" 배지.
- 왜: Seeking Alpha는 Quant 등급이 어느 구독에 포함되는지, 언제 갱신되는지를 명시한다. 지금 카드에는 두 줄뿐이고 알림 혜택이 빠졌다(`Pricing.jsx:134-137`).
- 노력: S
- 파일: `pages/Pricing.jsx:10-35`, `:119-149`
- 백엔드: `/api/billing/plans` 에 필드를 더하면 예. 프론트 상수로 시작하면 아니오.

**P3. 비로그인 구독 클릭 → 로그인 후 복귀**
- 무엇: 토스트 대신 `/login?next=/pricing&plan=PLUS` 로 이동. 로그인 후 원래 플랜 결제로 이어 준다.
- 왜: 지금은 토스트만 뜨고 사용자가 길을 다시 찾아야 한다(`Pricing.jsx:66-68`).
- 노력: S
- 파일: `pages/Pricing.jsx`, `pages/Login.jsx`
- 백엔드: 아니오.

**P4. 상단 설명을 사용자 언어로**
- 무엇: "리포트는 매일 정해진 시간에 자동으로 갱신됩니다. 구독하면 바로 최신 리포트를 볼 수 있습니다."
- 왜: 지금 문구는 내부 정책 설명이다(`Pricing.jsx:109-111`).
- 노력: S
- 파일: `pages/Pricing.jsx`
- 백엔드: 아니오.

### 3.8 Empty / loading / error states

**E1. 공통 스켈레톤 · 빈 상태 · 오류 컴포넌트**
- 무엇: `components/ui/` 에 `Skeleton`, `EmptyState`, `ErrorState(onRetry)` 3개. 텍스트 한 줄 로딩을 모두 교체.
- 왜: 레퍼런스 사이트들은 레이아웃 모양의 자리 표시자를 먼저 그린다 `[추정]`(이 문서의 출처로 확인하지 않았다). 이미 `PriceCard.jsx:6-15` 에 같은 패턴이 있다.
- 노력: M
- 파일: 신규 `components/ui/Skeleton.jsx`, `EmptyState.jsx`, `ErrorState.jsx`. 적용: `Home.jsx:58-60`, `CategoryView.jsx:41-43`, `MarketSnapshot.jsx:94-100`, `AssetDetail.jsx:278-284`, `ReportCard.jsx:8-17`, `Pricing.jsx:114-117`
- 백엔드: 아니오.

**E2. 영어 문구 일괄 한국어화**
- 무엇: `Loading …`, `No stored AI report …`, `Report unavailable`, `AI Research Report`, `Complete` 를 한국어로.
- 왜: 한 화면 안에서 언어가 섞인다.
- 노력: S
- 파일: `Home.jsx:59`, `CategoryView.jsx:42`, `ReportCard.jsx` 전반
- 백엔드: 아니오.

**E3. 리포트 대기 상태에 "알림 받기" 연결**
- 무엇: 대기 · 없음 상태 카드에 "리포트가 준비되면 알림 받기" 버튼. 즐겨찾기 추가 + 리포트 알림 켜기를 한 번에.
- 왜: 토스증권은 관심 자산 이벤트를 푸시로 알리고 상세로 이어 준다. 사용자가 생성을 트리거할 수 없으니 기다림을 알림으로 바꿔 준다.
- 노력: M
- 파일: `components/ReportCard.jsx`, `store/favoriteStore.js`
- 백엔드: 아니오(`report_enabled` 와 즐겨찾기 API가 있다). 자산별 리포트 알림을 원하면 예.

### 3.9 Trust signals

**T1. 데이터 출처 · 기준 시각 한 줄 규칙**
- 무엇: 숫자가 있는 모든 블록 하단에 같은 형식 한 줄. `출처 {provider} · 기준 {as_of} · {실시간|지연|예시 데이터}`.
- 왜: Yahoo는 가격 아래에 시각과 실시간 여부를, 데이터 제공자와 지연은 도움말 표로 공개한다. Finviz는 지연 시간을 숨기지 않는다.
- 노력: S (컴포넌트), 백엔드 필드에 따라 M
- 파일: H1의 `components/DataFreshness.jsx` 재사용
- 백엔드: 예(H1과 같다).

**T2. 예시 데이터 배지는 눈에 띄게**
- 무엇: 예시 데이터 자산은 가격 옆에 노란 테두리 배지 `예시 데이터`. 툴팁 "실시간 시세 대상이 아닌 자산은 예시 값을 보여줍니다". 등락 색(빨강/파랑)은 회색으로 낮춘다.
- 왜: 가짜 숫자를 진짜처럼 보이면 신뢰가 한 번에 무너진다. Finviz처럼 상태를 명시한다.
- 노력: S
- 파일: `components/DataFreshness.jsx`, `CategoryView.jsx:74-92`, `AssetDetail.jsx:336-341`
- 백엔드: 예(H1과 같다).

**T3. 리포트 품질 배지 정의 한 곳에**
- 무엇: `utils/constants.js` 에 품질 상태 → 라벨 · 색 · 설명 맵. ReportCard와 챗봇 출처 라인이 같은 맵을 쓴다.
- 왜: Morningstar는 애널리스트 등급과 정량 등급을 항상 같은 이름으로 구분한다. 상태 이름이 화면마다 다르면 배지가 의미를 잃는다.
- 노력: S
- 파일: `utils/constants.js`, `components/ReportCard.jsx`, `components/ChatMessageList.jsx`
- 백엔드: 아니오(enum 확정은 백엔드와 합의).

**T4. 면책 · 데이터 출처 푸터**
- 무엇: 전역 푸터에 "투자 권유 아님 · 데이터 출처 및 지연 안내" 링크. 상세 페이지 하나(정적 마크다운 렌더)로 연결.
- 왜: Yahoo는 거래소별 지연과 제공자를 도움말 페이지에 정리한다. Google Finance는 정보 제공 목적임을 밝힌다.
- 노력: S
- 파일: `App.jsx`(푸터), 신규 정적 페이지 1개 또는 모달
- 백엔드: 아니오.

---

## 4. 우선순위 (사용자 가치 / 노력 상위 10)

| 순위 | ID | 추천 | 노력 | 백엔드 | 이유 |
|---|---|---|---|---|---|
| 1 | R1 | 리포트 생성 시각 · 품질 배지(`Complete` 교체) | S | 생성 시각은 아니오 | `sanitized_unreviewed` 를 "완료"로 보이는 오해를 막는다. 데이터는 이미 있다 |
| 2 | T2 · H1 | 예시 데이터 배지 · 기준 시각 공통 컴포넌트 | S | 예(필드 노출) | 가짜 숫자를 진짜로 오인하는 위험이 가장 크다 |
| 3 | R4 · E2 | 상태 문구 한국어화와 사용자 관점 재작성 | S | 아니오 | 비용이 가장 작고 모든 리포트 화면에 걸친다 |
| 4 | C1 | 신고 사유 전송 · `already_reported` 안내 | S~M | 예 | 지금 사유 선택이 무시되는 버그성 결함이다 |
| 5 | R2 · R5 | 강세/약세 요약 2칸 · 면책 한 줄 | S | 아니오 | 이미 받은 필드로 리포트 가독성을 크게 올린다 |
| 6 | P1 | 리포트 미리보기 페이월(고정 샘플로 시작) | M | 아니오(샘플) | 지금 블러 아래가 빈 상태라 전환 동기가 없다 |
| 7 | D1 | 가격 차트(기존 `SparklineChart` 확장) | M | 아니오 | 종목 상세에 차트가 없다. `history_prices` 가 이미 온다 |
| 8 | M1 · M3 | 구독 관리 블록 · 토글 즉시 피드백 | S | 아니오 | 구독 상태를 볼 곳이 없고, 저장 실패가 조용히 묻힌다 |
| 9 | B1 · B2 | 비PRO 챗봇 잠금 안내 · 남은 횟수 | S~M | B2는 예 | PRO 전환 입구이자 30회 한도의 사용자 규칙화 |
| 10 | M2 | 알림 종류 × 채널 표(기존 필드 사용) | M | 아니오 | 이미 있는 설정이 화면에 없다 |

다음 후보: C2(소프트 숨김 UI, 백엔드 숨김 전환과 함께), R3(출처 목록), E1(공통 스켈레톤), D4(뉴스 타임라인), M4(Telegram 딥링크).

---

## 5. 하지 말 것

- **실시간 트레이딩 UI.** 호가창, 주문 버튼, 틱 깜빡임(Yahoo의 실시간 플래시)을 들이지 않는다. 시세는 스케줄 · 캐시 기반이고 매매 기능이 없다. 깜빡임은 실시간이 아닌 데이터를 실시간처럼 보이게 한다.
- **"리포트 지금 생성" 버튼 · 새로고침으로 리포트 재생성.** 사용자 요청 생성 금지 정책과 비용 규칙(`AGENTS.md` 9 · 14절)에 어긋난다. 대기 상태는 알림 받기로 대신한다.
- **매수/매도 등급 · 목표가 · 별점.** Seeking Alpha Quant의 Strong Buy~Strong Sell, Morningstar 별점은 차용하지 않는다. 우리 리포트는 사람 애널리스트 검수가 없는 단계가 있고, 토스증권도 매수·매도 권유를 배제한다. 차용할 것은 "갱신 주기 명시"와 "불확실성 · 검수 상태를 언어 라벨로" 두 가지뿐이다.
- **Koyfin식 열 커스터마이즈 · 대시보드 빌더.** 자산 수가 카테고리별 10개 안팎이다. 고정 열 1~2개 추가(스파크라인, 리포트 유무)로 충분하다.
- **TradingView식 차트 드로잉 · 지표 · 아이디어 게시.** 커뮤니티는 짧은 댓글 중심이다. 차트 첨부는 모더레이션 부담만 키운다.
- **네이버식 팔로우 · 인플루언서 배지 · 프로필 피드.** 사용자 규모에 비해 이르다. 인기 댓글 상단 고정(C4)만 가져온다.
- **유료 사용자에게도 광고 · 업셀 배너.** Seeking Alpha의 무료 사용자 광고 컬럼은 무료 등급에만 의미가 있다.
- **새 디자인 시스템 · 라우터 교체.** 공통 컴포넌트는 기존 `components/ui/Button.jsx` 옆에 Tailwind로 추가한다.
- **예시 데이터를 실제 시세와 같은 색 · 같은 크기로 보이기.** 등락 색은 예시 데이터에서 낮춘다(T2).

---

## 부록: 확인하지 못한 레퍼런스

- Morningstar 원문 페이지(`morningstar.com/investing-terms/fair-value-uncertainty`, `morningstar.com/stocks/uncertainty-…`)는 403으로 열리지 않았다. 내용은 검색 요약과 Morningstar 방법론 PDF 목록으로만 확인했다.
- 토스증권 종목 상세 화면 배치(커뮤니티 · 뉴스 탭 위치)는 기사에 없어 확인하지 못했다.
- Robinhood 온보딩 화면은 확인하지 못했다.
- Seeking Alpha 비구독자에게 Quant 박스가 어떻게 보이는지는 확인하지 못했다.
- Perplexity Finance 종목 페이지의 인용 표시 방식은 공식 문서가 없다. 3자 가이드로만 확인했다.
- Finviz 지연 시간은 출처마다 수치가 달라 `[추정]` 으로 둔다.
- 네이버페이 증권의 신고 절차 · 숨김 글 표시 방식은 공개 자료에서 찾지 못했다.
