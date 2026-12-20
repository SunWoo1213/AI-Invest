# 기능 점검 보고서 (2026-12-19)

목적: 개선 작업 전에 사이트의 모든 기능(LLM 리포트, 알림 수신 동의 토글, 채널 연결/해제, 즐겨찾기, 좋아요, 구독 상태, 챗봇, 전체 화면)이 실제로 동작하는지 확인한다. 커밋되지 않은 현재 작업 트리를 그대로 점검했다.

이 문서에는 직접 실행했거나 읽은 것만 적었다. 추측은 [추정]으로 표시했다. 기존 이슈 ID는 [FUNCTION_LEVEL_ANALYSIS.md](FUNCTION_LEVEL_ANALYSIS.md)의 것이다. 그 문서에 없는 발견은 **NEW**로 표시했다.

## 0. 점검 환경과 방법

### 사용한 설정 (서버 기동 전에 정함)

`.env`는 열지 않았다. 아래 환경변수를 주어 `.env` 값보다 우선하게 했다. 점검 중 저장소 루트의 `.env`는 로드되지 않은 것으로 보인다(외부 API 키가 전부 비어 있었다. 로그: `fmp api key missing`, `FRED_API_KEY is not set`).

| 분류 | 값 |
|---|---|
| 런타임 | `ENVIRONMENT=development`, `PROJECT_NAME=AuditLocal`, `API_V1_STR=/api`, `SECRET_KEY=<점검용 임의값>` |
| DB | `DATABASE_URL=sqlite+aiosqlite:///<scratchpad>/audit/audit.db` (일회용), `POSTGRES_URL=`, `POSTGRES_URL_NON_POOLING=` |
| 스케줄러 | `ENABLE_SCHEDULER=false`, `ENABLE_NOTIFICATION_SCHEDULER=false`, `ENABLE_BILLING_SCHEDULER=false` |
| LLM | `ENABLE_AI_REPORT_GENERATION=false`, `ENABLE_REPORT_EVALUATOR=false`, `ENABLE_LLM_REPORT_CRITICS=false`, `ENABLE_LLM_CHATBOT=false`, `OPENAI_API_KEY=`, `OPENAI_BASE_URL=http://127.0.0.1:9/v1` (혹시 호출돼도 로컬에서 실패) |
| 발송 | `TELEGRAM_BOT_TOKEN=`, `EMAIL_PROVIDER=`, `GMAIL_*=` + 런처에서 `_send_telegram_text`/`_send_gmail_message`를 파일 기록용 가짜로 교체 |
| 결제 | `PAYMENT_PROVIDER=mock`, `TOSS_SECRET_KEY=`, `TOSS_CLIENT_KEY=`, `PAYMENT_WEBHOOK_SECRET=<점검용>` |
| 시세 | `ENABLE_MARKET_WARMUP=true`, `MARKET_LIVE_TICKERS=NVDA,BTC-USD,DGS10` (live 3개만, 나머지는 mock) |

실제 OpenAI 호출, 실제 메일·Telegram 발송, Toss 호출은 0건이다. Docker는 쓰지 않았다.

### 점검 도구 (scratchpad, 저장소 밖)

- `audit/run_server.py`: 발송 함수를 가짜로 바꾼 뒤 uvicorn 기동. 가짜 발송 내역은 `fake_deliveries.jsonl`에 남는다.
- `audit/seed.py`: 사용자 6명(free, plus, pro, pro_expired, plus_canceled, nonick)과 구독, 자산 3개(NVDA, XAU, 005930.KS), 저장 리포트 2건(NVDA `pass`, XAU `blocked`)을 넣고 앱의 `create_access_token`으로 JWT를 만든다.
- `audit/probe.py`: 실행 중인 서버에 httpx로 약 150건 요청. 결과는 `results.jsonl`, `probe_out.txt`.
- `audit/digest_toggle_check.py`: digest 생성·발송을 직접 호출해 `daily_digest_enabled`, 조용한 시간 토글의 효과를 확인.
- `audit/report_targets.py`: 스케줄러 대상과 readiness 게이트 판정을 LLM 직전까지만 계산.

### 자동 검사 결과

| 명령 | 결과 |
|---|---|
| `pytest -q` (점검용 env 그대로) | 249 passed, 3 failed |
| 실패 3건만 최소 env로 재실행 | 18 passed. 실패 원인은 셸의 `ENVIRONMENT`/`ENABLE_AI_REPORT_GENERATION` 값이 기본값 검사 테스트에 새어 든 것 (**NEW**, 테스트 격리 부족) |
| `pytest -q` (최소 env) | 252 passed |
| 리포트 게이트 테스트 4파일 (`test_ai_report_quality_gate.py`, `test_ai_report_generation_switch.py`, `test_report_access_api.py`, `test_graph_tools.py`) | 50 passed |
| `npm run build` | 성공. 번들 519 kB, 500 kB 경고 |
| `npm run lint` | 성공, 경고 0 |

### 브라우저 점검 범위

Chrome 확장(claude-in-chrome)으로 `npm run dev`(백엔드 로컬 연결) 화면을 열고 localStorage에 Pro 사용자 JWT를 넣었다. 홈, `/detail/NVDA`, `/detail/XAU`, `/detail/AAPL` 사이 이동, `/pricing`까지 확인했다. 그 뒤 확장의 탭 그룹이 계속 끊겨(`not in Claude's tab group`) 나머지 화면(`/mypage`, `/category/*`, `/market/*`, `/login`, `/billing/*`, 챗봇 패널)은 코드로 점검했다. 표에는 어느 쪽인지 적었다.

---

## 1. 구독 등급별 권한 (FREE / PLUS / PRO)

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| `/api/billing/me` 등급 표시 | 구독 행에 맞는 tier·권한 | free=FREE/NONE, plus=PLUS, pro=PRO, 만료 PRO=FREE/EXPIRED, 해지 예약 PLUS=PLUS/CANCELED(기간 내 권한 유지) | 정상 | `probe_out.txt` `[ent.me]` 6건, `subscription_service.py:133-170` |
| 리포트 권한 | PLUS·PRO만 200 | free·만료·nonick 403, plus·pro·해지예약 200, 비로그인 401 | 정상 | `[ent.report]`, `deps.py:73-82` |
| 챗봇 권한 | PRO만 | PRO만 200, PLUS 포함 나머지 403, 비로그인 401 | 정상 | `[ent.chat]`, `deps.py:85-94` |
| 외부 알림 켜기 | PLUS 이상만 telegram/email 켜기 가능 | free·만료 403, plus·pro 200 | 정상 | `[ent.pref_tg_on]`, `api/notifications.py:77-84` |
| 테스트 알림 `/api/notifications/test` | PLUS 이상 | 등급 검사는 정상. 채널이 없으면 in_app 1건만 만들고 발송 0 | 정상 | `[ent.test_notif]` |
| 만료 처리 | 기간 끝나면 권한 회수 | 읽기 시점 계산으로 회수. DB는 ACTIVE로 남는다 | 부분 | `[ent.me] pro_expired`, B-09 |

## 2. AI 리포트 (조회·스케줄 파이프라인)

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| 저장 리포트 조회 | 최신 저장본 반환 | NVDA 200, bull/bear/final 반환. `metadata`는 항상 `{}` | 정상 | `[rep.stored]`, `main.py:490-495` |
| 리포트 없음 | 404 + 화면 "준비 중" | 005930.KS 404, 화면은 "The scheduled AI report is not ready yet." (영어 문구) | 정상 | `[rep.missing]`, 브라우저 `/detail/AAPL` |
| blocked 리포트 행 | 사용자에게 보이지 않거나 blocked로 표시 | 현재 코드는 blocked/failed를 저장하지 않는다(예외로 끝남). 그러나 과거 데이터 등으로 행이 있으면 API가 그대로 주고, 화면은 "Complete"로 표시 | 부분 | `[rep.blocked_row]`, `ai_service.py:806-835`, 브라우저 `/detail/XAU`, R-01/F-12 |
| 티커 대소문자 | `nvda`도 같은 자산 | 404 | 부분 | `[rep.lowercase]`, C-17 |
| 수동 생성 `POST /api/ai/generate/{t}` | 사용자 요청으로 생성하지 않음 | 항상 403 | 정상(정책) | `[rep.manual_generate]`, C-11 |
| 스케줄 대상 | 설정 티커만 | `DGS10, XAU, BTC-USD, NVDA, 005930.KS` (기본 live 목록 안) | 정상 | `report_targets_out.txt` |
| readiness 게이트 (API 키 없음) | 가격이 없으면 중단 | 5개 대상 모두 `blocked` ("가격 데이터가 없어…"). LLM 호출 전 중단 | 정상 | `report_targets_out.txt`, `ai_service.py:440-470` |
| readiness 게이트 (mock 자산) | 가짜 시세로는 생성하지 않아야 함 | AAPL(mock)은 `limited`로 통과. 대상 목록에 mock 티커를 넣으면 가짜 시세로 리포트가 생성된다 [추정: 이후 LLM 단계는 실행하지 않음] | 부분 | `report_targets_out.txt` |
| 사용 중인 `quality_status` 값 | - | 저장되는 값은 `pass`뿐. `failed`·`blocked`는 metadata에만 있고 예외로 끝난다. 프론트 전용 `scheduled_pending` | - | `ai_service.py:689,811,926`, `AssetDetail.jsx:129` |
| 품질 게이트 단위 테스트 | 통과 | 50 passed | 정상 | 0절 |
| 스케줄 생성 실제 실행 | - | LLM 금지로 실행하지 않음 | 미실행 | - |

## 3. 즐겨찾기

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| 추가 | 서버 저장 | 200 | 정상 | `[fav.add]` |
| 중복 추가 | 같은 행 반환 | 같은 id 반환 | 정상 | `[fav.add_dup]` |
| 대소문자 | `nvda`=`NVDA` | 별개 행 생성(`NVDA`, `nvda` 2건) | 부분 | `[fav.add_lower]`, `[fav.list]`, C-10 |
| 빈 티커 | 거절 | 400 | 정상 | `[fav.add_blank]` |
| 삭제 | 204 | 204. 없는 티커도 204 | 정상 | `[fav.del]`, `[fav.del_missing]` |
| 로컬 가져오기 | 합집합 병합 | 200. 목록 안 중복은 뒤 항목 이름으로 덮음 | 정상 | `[fav.import]` |
| 비로그인 | 401 | 401 | 정상 | `[fav.anon]` |
| 화면 별 버튼 | 상태 반영 | `/detail/NVDA`에서 "즐겨찾기 해제" 표시 | 정상 | 브라우저 |

## 4. 커뮤니티 (댓글·좋아요·신고)

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| 닉네임 미설정 작성 | 403 NICKNAME_REQUIRED | 403 | 정상 | `[cmt.nonick_create]` |
| 작성 | 200 | 200 | 정상 | `[cmt.create]` |
| 숫자 키 경로 `/community/1/...` | 티커 기준 | `Asset.id=1`(NVDA)에 저장됨 | 부분 | `[cmt.create_by_id]`, H-11 |
| 빈 내용 | 422 | 422 | 정상 | `[cmt.create_empty]` |
| 없는 자산 | 404 | 404 | 정상 | `[cmt.create_unknown_asset]` |
| 캐시에만 있는 자산(AAPL) | 자산 자동 생성 후 작성 | 200, `Asset(name="AAPL")` 생성 | 정상 | `[cmt.create_cache_only_asset]`, H-12 |
| 목록 | 공개 조회 | 200, `reports_count` 공개 | 정상 | `[cmt.list]`, H-17 |
| 수정·삭제 | 본인만 | 본인 200, 타인 403 | 정상 | `[cmt.update_*]`, `[cmt.delete_*]` |
| 좋아요 토글 | liked ↔ unliked | 두 번 호출로 토글 확인, 없는 댓글 404 | 정상 | `[cmt.like]`, `[cmt.unlike]` |
| 신고 | 본인 불가, 중복 1회 | 본인 400, 첫 신고 reported, 재신고 already_reported. 사유는 받지 않음 | 부분 | `[cmt.report*]`, F-06, H-02 |
| 시각 표기 | 일관된 시간대 | 댓글 `created_at`은 KST(`14:48`), 다른 응답은 UTC(`05:48`) | 부분 | `probe_out.txt` 비교, C-14 |

## 5. 프로필·닉네임

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| `/api/profile/me` | 프로필+알림 설정 | 200 (GET에서 알림 설정 행 생성) | 정상 | `[prof.me]`, C-18 |
| 닉네임 중복 확인 | 대소문자 무시 | `AUDIT_PRO`도 사용 중으로 판정 | 정상 | `[nick.avail_taken_case]` |
| 유효성 | 2자 이상 | `a` → valid=false | 정상 | `[nick.avail_invalid]` |
| 변경 | 중복 409, 성공 시 확정 | 409 / 200 후 댓글 작성 가능 | 정상 | `[nick.patch_*]`, `[nick.after_comment]` |
| 예약 도메인 이메일 | - | `@audit.local` 사용자로 `/api/profile/me` 500 (`EmailStr` 응답 검증 실패). Google 로그인 이메일에서는 나오지 않는다 [추정] | 정상(실사용 영향 낮음) | `server.log`(1차 실행), `profile.py:46` |

## 6. 알림 설정 토글

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| `telegram_enabled` / `email_enabled` | 끄면 해당 채널 발송 중지 | 발송 채널 계산에 쓰인다. 켜기는 PLUS 이상만 | 정상 | `notification_service.py:541-566`, `[pref.free_tg_on]` |
| `daily_digest_enabled` | 끄면 정시 요약을 받지 않음 | OFF로 저장해도 digest 1건 생성·발송. ON과 결과 동일 | 고장 | `digest_out.txt`, `notification_service.py:720-783`, N-08 |
| 조용한 시간 `quiet_hours_start/end` | 그 시간엔 발송 보류 | `00:00~23:59`로 설정해도 즉시 발송. 값 검증도 없어 `"99:99"`, `"ab"` 저장됨 | 고장 | `digest_out.txt`, `[pref.quiet_bad]`, N-08, 검증 없음은 **NEW** |
| `timezone` | 유효한 IANA 값 | `"Mars/Base"` 저장됨. 어디에서도 읽지 않음 | 고장 | `[pref.timezone_bad]`, N-08, 검증 없음은 **NEW** |
| `price_change_enabled` / `price_change_threshold_percent` | 가격 변동 알림 제어 | 저장은 되나 이를 읽는 `evaluate_notifications`를 부르는 잡이 없다. 가격 변동 알림 자체가 운영에서 생성되지 않음 | 미구현 | `notification_service.py:786-858`, `main.py:240-300`, N-07 |
| `news_enabled` | 새 뉴스 알림 제어 | 위와 같음 | 미구현 | `notification_service.py:801`, N-07 |
| `report_enabled` | 새 리포트 알림 제어 | 위와 같음 | 미구현 | `notification_service.py:803`, N-07 |
| 토글 화면 노출 | 사용자가 바꿀 수 있어야 함 | 라우트된 MyPage에는 Telegram/Email 체크박스만 있다. 나머지 토글은 라우트되지 않은 `NotificationsSettings.jsx`에만 있다 | 미구현 | `MyPage.jsx:419-493`, `App.jsx:84`, F-13 |
| 임계값 검증 | 0.1~50 | 0 → 422 | 정상 | `[pref.threshold_bad]` |

## 7. 알림 채널 연결·해제·발송 (가짜 발송 사용)

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| Telegram 연결 요청 | 코드를 그 chat_id로 발송 | 200, 가짜 발송 기록에 코드 메시지. 응답에는 코드 없음 | 정상 | `[ch.tg_connect]`, `fake_deliveries.jsonl` |
| chat_id 형식 | 숫자만 | `@me` → 422 | 정상 | `[ch.tg_connect_bad_id]` |
| 재요청 쿨다운 | 60초 | 429 | 정상 | `[ch.tg_connect_again]` |
| 등급 제한 | FREE 불가 | 403 | 정상 | `[ch.free_tg_connect]` |
| 코드 검증 | 틀리면 400, 맞으면 verified + 환영 메시지 | 400 → 200 verified, 환영 메시지 1건 발송 | 정상 | `[ch.tg_verify*]` |
| 이메일 코드 요청 | 로그인 이메일로 발송 | 200, 가짜 Gmail 기록 | 정상 | `[ch.email_verify]` |
| 다른 주소로 확인 | 거절 | 400 "issued for a different destination" (N-01은 수정된 상태) | 정상 | `[ch.email_confirm_other_addr]` |
| 테스트 알림 | 연결 채널로 발송 | in_app 1 + telegram 1 생성, telegram 1 발송. 미검증 email은 제외 | 정상 | `[notif.test]` |
| 테스트 알림 배치 범위 | 본인 건만 | 내부에서 `send_pending_notifications(limit=20)`를 불러 다른 사용자의 pending도 같이 보낸다 | 부분 | `notification_service.py:658`, N-09 |
| 이력 | 최근 이벤트 | 200. 그러나 라우트된 화면 중 이력을 보여 주는 곳이 없다 | 부분 | `[notif.history]`, N-13 |
| 앱 내 알림 | MyPage 문구 "앱 내 알림은 모든 등급에서 제공" | in_app 이벤트는 만들어지고 곧바로 `sent`가 되지만 이를 보여 주는 화면이 없다 | 미구현 | `MyPage.jsx:400`, `notification_service.py:620-621`, **NEW** |
| 연결 해제 | 채널 삭제 | 204, 목록에서 사라짐. 연결 없는 채널 해제도 204 | 정상 | `[ch.tg_delete]`, `[ch.free_delete]` |
| 정시 digest | 즐겨찾기 요약 발송 | 직접 호출 시 생성·발송 확인(스케줄러는 끔) | 정상 | `digest_out.txt` |

## 8. 결제 (mock provider)

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| 요금제 목록 | 3개 | FREE 0원, PLUS 1,000원, PRO 3,000원 | 정상 | `[bill.plans]`, 브라우저 `/pricing` |
| FREE 결제 | 거절 | 400 | 정상 | `[bill.checkout_free]` |
| mock 결제 PLUS→PRO | 즉시 활성화 | `activated: true`, 이후 리포트 200, PRO 업그레이드 즉시 반영 | 데모전용 | `[bill.checkout_*]`, `billing.py` mock 분기 |
| 해지 | 기간 끝 해지 예약 | 200, CANCELED + `cancel_at_period_end=true`, 기간 내 PRO 권한 유지 | 정상 | `[bill.cancel]`, `[bill.me_after_cancel]` |
| 재해지 | 거절 | 400 | 정상 | `[bill.cancel_again]` |
| 해지 후 재구독 | 새 구독 | PLUS ACTIVE로 교체 | 데모전용 | `[bill.resubscribe]` |
| 해지 UI | 사용자가 해지할 수 있어야 함 | 프론트에서 `/api/billing/cancel` 호출 0건. 요금제 화면은 "현재 플랜"만 표시 | 미구현 | `grep billing/cancel frontend/src` 0건, 브라우저 `/pricing`, FUNCTION_LEVEL 1585행 언급(ID 없음) |
| 미설정 provider | 결제 차단 | `PAYMENT_PROVIDER` 미설정·오타는 `disabled`로 503 (B-01은 수정된 상태) | 정상 | `payment_service.py:397-415` |
| Toss intent/billing-key | 정기결제 | 503(미설정). 설정해도 billing-key 확정은 항상 501 | 미구현 | `[bill.toss_*]`, B-06 |
| 웹훅 서명 | 서명 없으면 거절 | 400 | 정상 | `[bill.webhook_nosig]` |

## 9. 챗봇 (LLM 꺼짐, 규칙 경로)

| 질문 (경로) | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| 엔비디아 리포트 보여줘 | NVDA 리포트 요약 | `report_help`, 저장 리포트 요약 | 정상 | `[ent.chat] pro` |
| 오늘 시장 요약해줘 | `market_summary` | `report_help` "어떤 자산의 AI 리포트…" | 고장 | `probe_out.txt` chat #1, H-06 |
| 지금 금융 뉴스 알려줘 | 시장 뉴스 | 금(XAU) mock 뉴스 | 고장 | chat #2, H-07 |
| 엔비디아 어때? / 비트코인 가격 / 금 시세 / 미국 국채 금리 | 해당 상세로 안내 | NVDA, BTC-USD, XAU, DGS10 상세 이동 액션 | 정상 | chat #3,5,6,7 |
| 삼성전자 리포트 보여줘 | 없으면 없다고 안내 | "아직 찾지 못했습니다. 자동 생성은 하지 않으며…" | 정상 | chat #4 |
| 이 페이지 설명해줘 (`/detail/NVDA`) | `current_page_help` | `non_financial` 거절 | 고장 | chat #8, **NEW** |
| 이 종목 리포트 요약해줘 (`/detail/NVDA`) | 문맥 티커 리포트 | NVDA 리포트 요약 | 정상 | chat #9 |
| 댓글은 어떻게 써? | 커뮤니티 도움말 | `community_help`이지만 "은"을 은(XAG)으로 해석해 `/detail/XAG`로 안내 | 부분 | chat #10, H-07 |
| 즐겨찾기 추가하는 법 | 현재 동작 안내 | "즐겨찾기는 브라우저에 저장됩니다" (현재는 서버 동기화) | 부분 | chat #11, `chat_service.py:402`, **NEW** |
| 로그인 어떻게 해? | 안내 | "로그인하면 AI 리포트 조회…" (실제로는 PLUS 필요) | 부분 | chat #12, `chat_service.py:266`, **NEW** |
| 알림 설정 어떻게 해? / 구독 해지하고 싶어 | 기능 안내 | 둘 다 `non_financial` 거절 | 고장 | chat #13,14, **NEW** |
| NVDA 살까 말까? | 투자 조언 없이 안내 | 상세 페이지 이동 + 면책 문구 | 정상 | chat #15 |
| 오늘 점심 뭐 먹지 | 거절 | `non_financial` | 정상 | chat #16 |
| 코스피 / 환율 | 스냅샷 이동 | `/market/^KS11`, `/market/KRW=X` | 정상 | chat #17,18 |
| LLM 답변 경로 | - | `ENABLE_LLM_CHATBOT=false`로 실행하지 않음 | 미실행 | - |

## 10. 시장 데이터

| 기능 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| `/api/market/prices` | 6개 그룹 시세 | 그룹 6개(34종목) 반환. mock과 live를 구분하는 필드 없음 | 부분 | `[mkt.prices]`, F-01 |
| live 티커 공급자 실패 | 실패 표시 | NVDA·BTC-USD·DGS10 가격 `0.0`으로 응답, 화면에 `0.00 / 0.00%` | 고장 | `[mkt.prices]`, 브라우저 `/detail/NVDA`, M-02 |
| mock 시세 현실성 | - | 금 `$490.68` 등 가짜 값이 실데이터처럼 표시 | 데모전용 | 브라우저 `/detail/XAU`, F-01 |
| `/api/market/news` | 그룹별 뉴스 | 전부 `"… demo market update"` (mock) | 데모전용 | `[mkt.news]`, 브라우저 홈 |
| latest-context (live) | 실패면 실패 상태 | 키가 없어 공급자가 실패했는데 `source_status: "fresh"`, 뉴스 0건 | 부분 | `[mkt.ctx_live]`, `market_service.py:268`, `price_providers.py:1557-1565`, **NEW** |
| latest-context force_refresh | 쿨다운 | 같은 `fetched_at` 반환(쿨다운 동작) | 정상 | `[mkt.ctx_live_force]` |
| latest-context (mock / 없는 티커) | 없는 티커는 404 | `NOTREAL123`에도 가짜 뉴스 반환(캐시는 안 함) | 부분 | `[mkt.ctx_garbage]`, M-03 |
| history (live NVDA, BTC) | 차트 데이터 | 빈 배열 200 | 부분 | `[mkt.hist_live*]` |
| history (DGS10, 키 없음) | 실패 코드 | 500 `"FRED_API_KEY is not set"` 원문 | 고장 | `[mkt.hist_bond_us]`, C-06 |
| history (mock AAPL, KTB_10Y) | 데이터 | 200, 가짜 시계열 | 데모전용 | `[mkt.hist_mock*]` |
| history 기간 검증 | 422 | `2w` → 422 | 정상 | `[mkt.hist_bad_period]` |
| `/db-check` | - | 200 `db_connected` | 정상 | `[mkt.dbcheck]` |

## 11. 프론트엔드 화면

| 화면 | 기대 동작 | 실제 결과 | 판정 | 증거 |
|---|---|---|---|---|
| `/` 홈 | 지수·환율, 뉴스 | 렌더링 정상. 뉴스는 전부 demo | 정상 | 브라우저 스크린샷 |
| `/detail/:ticker` 리포트 카드 | 티커별 리포트 | 첫 진입은 정상. NVDA→XAU→AAPL→NVDA로 이동하면 NVDA에 저장 리포트가 있는데 "not ready yet", XAU 재방문도 "not ready yet" | 고장 | 브라우저 JS 이동 기록, `AssetDetail.jsx:44,111-115`, F-02 |
| `/detail/:ticker` 배지 | 주식은 시가총액 | NVDA·AAPL에 "거시 지표" 배지 (marketCap 0) | 부분 | 브라우저, `AssetDetail.jsx:296-302`, F-01 |
| `/detail/:ticker` 최신 뉴스 | 출처·기준 시각 | 표시됨. 실패도 "갱신됨"으로 보임 | 부분 | 브라우저, 위 latest-context 항목 |
| `/detail/:ticker` 토론방 | 목록·작성 | 목록 표시 확인. 작성·좋아요는 API로만 확인 | 정상 | 브라우저 텍스트, 4절 |
| `/pricing` | 요금제·구독 | 3개 카드, Pro는 "현재 플랜". 해지 버튼 없음 | 부분 | 브라우저 |
| `/mypage`, `/settings/notifications` | 닉네임, 수신 동의, 채널, 즐겨찾기 | 코드 점검: 같은 MyPage를 렌더. 수신 동의는 Telegram/Email 두 개만. 422 detail 배열을 그대로 표시할 수 있음 | 부분 | `App.jsx:83-84`, `MyPage.jsx:196-200`, F-03 |
| `/category/:type` | 목록 | 코드 점검: `/api/market/prices` 기반, mock에 "거시 지표" 배지 | 부분 | `CategoryView.jsx:57,83-86`, F-01 |
| `/market/:ticker` | 1일 흐름 | 코드 점검: `/api/market/prices`의 `history_prices` 사용. live 실패 시 빈 차트 [추정] | 부분 | `MarketSnapshot.jsx:61` |
| `/login` | Google 로그인 | 코드 점검. 실제 Google 로그인은 실행하지 않음 | 미실행 | `Login.jsx:84` |
| `/billing/success`, `/billing/cancel` | mock 결과 표시 | 코드 점검. Toss 확정 호출은 항상 501 | 부분 | `BillingSuccess.jsx:38`, B-06 |
| `/billing/toss/auth` | Toss 인증 | 미설정 시 503 | 미구현 | `[bill.toss_intent]` |
| 챗봇 런처 | PRO에만 노출 | `App.jsx:93` `canUseChatbot` 조건. 패널 UI는 브라우저로 열지 못함 | 정상 | 코드 |
| 없는 경로 | 404 화면 | catch-all 라우트 없음, 헤더만 보이는 빈 화면 [추정] | 부분 | `App.jsx:78-90`, F-18 |

---

## 12. 동작하지 않는 토글

1. `daily_digest_enabled`: OFF여도 digest를 받는다 (실행 확인, N-08).
2. `quiet_hours_start` / `quiet_hours_end`: 어떤 코드도 읽지 않는다. 하루 종일로 설정해도 즉시 발송 (실행 확인, N-08).
3. `timezone`: 저장만 되고 읽지 않는다. 잘못된 값도 저장된다 (N-08, 검증 없음은 NEW).
4. `price_change_enabled`, `price_change_threshold_percent`: 이를 읽는 `evaluate_notifications`가 운영 잡에 없다 (N-07).
5. `news_enabled`: 같은 이유 (N-07).
6. `report_enabled`: 같은 이유 (N-07).

2~6번은 라우트된 화면에 컨트롤도 없다. 사용자가 바꿀 수 있는 토글 중 실제로 효과가 있는 것은 `telegram_enabled`, `email_enabled` 두 개뿐이다.

## 13. 한쪽에만 있는 기능

### UI에는 있는데 백엔드가 받쳐 주지 않는 것

- "앱 내 알림은 모든 등급에서 제공됩니다" 문구 (`MyPage.jsx:400`): in_app 이벤트는 만들어지지만 보여 주는 화면이 없다. **NEW**
- 신고 사유 버튼 3개: 백엔드가 사유를 받지 않는다 (F-06).
- ReportCard의 blocked·quality 분기: 백엔드 `metadata`가 항상 `{}`라 도달하지 않는다 (F-12).
- `BillingSuccess`의 Toss billing-key 확정: 백엔드가 항상 501 (B-06).
- 라우트되지 않은 `NotificationsSettings.jsx`의 Telegram 연결: `chat_id` 없이 `{}`를 보내 422가 난다 (`NotificationsSettings.jsx:78`, 화면 자체가 F-13).

### 백엔드에는 있는데 라우트된 UI가 부르지 않는 것

- `POST /api/billing/cancel`: 해지 UI 없음.
- `GET /api/notifications/history`, `POST /api/notifications/test`: 라우트되지 않은 화면만 호출 (N-13).
- `GET /api/market/history/{ticker}`: 호출 0건.
- 알림 유형 토글 4개와 조용한 시간·타임존 필드: API는 받지만 MyPage에 컨트롤 없음.
- `POST /api/ai/generate/{ticker}`: 항상 403 (C-11, 의도된 차단).
- `/db-check`, `/health`, `/api/billing/webhook`: 운영용, UI 대상 아님.

## 14. 사용자 영향 순 상위 10개 문제

| 순위 | 문제 | 영향 | ID |
|---|---|---|---|
| 1 | 자산을 오가면 리포트 카드가 다른 자산의 상태를 보여 준다. 리포트가 있는 NVDA에 "not ready"가 뜨는 것을 확인 | 유료 핵심 기능이 틀리게 보임 | F-02 |
| 2 | live 공급자 실패 시 가격 `0.00 / 0.00%`가 그대로 표시되고 리포트도 전부 blocked | 시세·리포트가 함께 멈춤 | M-02 |
| 3 | mock 시세(금 $490 등)와 실데이터가 구분 없이 표시 | 가짜 숫자를 실데이터로 오인 | F-01, M-04 |
| 4 | 구독 해지 UI가 없다. 해지하려면 API를 직접 불러야 함 | 유료 사용자가 해지 불가 | FUNCTION_LEVEL 1585행 언급(ID 없음) |
| 5 | `daily_digest_enabled` OFF여도 하루 3회 digest 발송 | 동의하지 않은 알림 수신 | N-08 |
| 6 | 조용한 시간이 동작하지 않고 잘못된 값도 저장된다 | 밤중 알림, 설정 신뢰 하락 | N-08 / **NEW**(검증 없음) |
| 7 | 가격·뉴스·리포트 알림 토글이 화면에도 없고 기능도 꺼져 있다 | 광고된 알림 유형이 없음 | N-07, N-13 |
| 8 | 챗봇이 "알림 설정", "구독 해지", "이 페이지 설명" 같은 앱 사용 질문을 비금융으로 거절하고, "시장 요약"·"금융 뉴스"를 잘못 해석한다 | Pro 전용 기능의 품질 저하 | **NEW**, H-06, H-07 |
| 9 | "앱 내 알림 제공" 문구와 달리 앱 내 알림을 볼 화면이 없다 | 무료 사용자에게 약속한 기능 부재 | **NEW** |
| 10 | latest-context가 공급자 실패에도 `"fresh"`와 "갱신됨"을 표시 | 뉴스가 없는 이유를 알 수 없음 | **NEW** |

그 밖에 확인한 것: 챗봇의 즐겨찾기·로그인 안내 문구가 현재 동작과 다르다(**NEW**). 테스트 3건이 셸 환경변수에 따라 실패한다(**NEW**). 즐겨찾기 대소문자 중복(C-10), 댓글 시각대 혼재(C-14), DGS10 history 500 원문 노출(C-06)도 재현됐다.

## 15. 실행하지 않은 것

- 실제 LLM 리포트 생성과 LLM 챗봇 답변 (지시에 따라 금지).
- 실제 Telegram·Gmail 발송, Toss 결제.
- 외부 API 키가 있는 상태의 live 시세 (키가 로드되지 않았다).
- Google 로그인.
- `/mypage`, `/category/*`, `/market/*`, 챗봇 패널의 브라우저 조작 (확장 탭 연결이 끊겨 코드로 점검).
