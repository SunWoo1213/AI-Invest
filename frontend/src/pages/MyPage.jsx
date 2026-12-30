import { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Bell, CheckCircle2, Mail, Search, Smartphone, Star, UserRound } from "lucide-react";

import useAuthStore from "../store/authStore";
import useCatalogStore from "../store/catalogStore";
import useFavoriteStore from "../store/favoriteStore";
import useSubscriptionStore from "../store/subscriptionStore";
import { apiClient, authHeader } from "../utils/apiClient";
import { resolveAssetName } from "../utils/constants";
import { formatTicker } from "../utils/formatters";
import ThemeSwitch from "../components/ThemeSwitch";
import Button from "../components/ui/Button";
import Card from "../components/ui/Card";
import Notice from "../components/ui/Notice";
import { CARD_TITLE, PAGE_TITLE, buttonClass, cardClass, inputClass } from "../components/ui/styles";

const defaultPreferences = {
  telegram_enabled: false,
  email_enabled: false,
  price_change_enabled: true,
  news_enabled: true,
  report_enabled: true,
  daily_digest_enabled: false,
  price_change_threshold_percent: 3,
  quiet_hours_start: "",
  quiet_hours_end: "",
  timezone: "Asia/Seoul",
};

const normalizeNickname = (value) => String(value || "").trim().replace(/\s+/g, " ");

const maskDestination = (channel, value) => {
  const raw = String(value || "").trim();
  if (!raw) return "";
  if (channel === "email") {
    const [local, domain] = raw.split("@");
    if (!domain) return `${raw.slice(0, 2)}***`;
    const head = local.slice(0, 2);
    return `${head}${"*".repeat(Math.max(local.length - 2, 1))}@${domain}`;
  }
  // telegram chat_id 등 숫자/문자 식별자는 앞 2자리만 노출
  if (raw.length <= 3) return `${raw.slice(0, 1)}***`;
  return `${raw.slice(0, 2)}***${raw.slice(-2)}`;
};


export default function MyPage() {
  const [searchParams] = useSearchParams();
  const nextPath = searchParams.get("next");
  const { token, user, updateUser } = useAuthStore();
  const { favorites, addFavorite, removeFavorite, syncWithServer, isSyncing, syncError } = useFavoriteStore();
  const canUseNotifications = useSubscriptionStore(
    (state) => state.entitlements.can_use_notifications
  );

  const catalogStatus = useCatalogStore((state) => state.status);
  const catalogAssets = useCatalogStore((state) => state.assets);
  const byTicker = useCatalogStore((state) => state.byTicker);
  const headers = useMemo(() => authHeader(token), [token]);
  const [profile, setProfile] = useState(null);
  const [nicknameDraft, setNicknameDraft] = useState(user?.nickname || "");
  const [availabilityStatus, setAvailabilityStatus] = useState("idle");
  const [availabilityMessage, setAvailabilityMessage] = useState("");
  const [lastCheckedNickname, setLastCheckedNickname] = useState("");
  const [preferences, setPreferences] = useState(defaultPreferences);
  const [channels, setChannels] = useState([]);
  const [telegramCode, setTelegramCode] = useState("");
  const [telegramChatId, setTelegramChatId] = useState("");
  const [emailCode, setEmailCode] = useState("");
  const [emailAddress, setEmailAddress] = useState(user?.email || "");
  const [statusMessage, setStatusMessage] = useState("");
  const [assetQuery, setAssetQuery] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const loadProfile = useCallback(async () => {
    if (!token) return;
    setIsLoading(true);
    try {
      const [profileRes, channelRes] = await Promise.all([
        apiClient.get("/api/profile/me", { headers }),
        // 채널 조회 실패가 프로필 로딩 전체를 막지 않도록 개별 fallback 처리
        apiClient.get("/api/notifications/channels", { headers }).catch(() => ({ data: [] })),
      ]);
      const nextProfile = profileRes.data;
      setProfile(nextProfile);
      setNicknameDraft(nextProfile.nickname || "");
      setPreferences({ ...defaultPreferences, ...(nextProfile.notification_preferences || {}) });
      setChannels(Array.isArray(channelRes.data) ? channelRes.data : []);
      setEmailAddress((current) => current || nextProfile.email || "");
      updateUser({
        id: nextProfile.id,
        email: nextProfile.email,
        nickname: nextProfile.nickname,
        nickname_confirmed: nextProfile.nickname_confirmed,
        profile_complete: nextProfile.profile_complete,
      });
      await syncWithServer(token);
      setStatusMessage("");
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "마이페이지 정보를 불러오지 못했습니다.");
    } finally {
      setIsLoading(false);
    }
  }, [headers, syncWithServer, token, updateUser]);

  useEffect(() => {
    loadProfile();
  }, [loadProfile]);

  useEffect(() => {
    const normalized = normalizeNickname(nicknameDraft);
    if (normalized !== lastCheckedNickname) {
      setAvailabilityStatus("idle");
      setAvailabilityMessage("");
    }
  }, [lastCheckedNickname, nicknameDraft]);

  const assetOptions = useMemo(
    () => catalogAssets.map((asset) => ({ symbol: asset.ticker, name: asset.displayName, categoryKey: asset.group })),
    [catalogAssets]
  );

  const filteredAssets = useMemo(() => {
    const query = assetQuery.trim().toLowerCase();
    if (!query) return assetOptions.slice(0, 8);
    return assetOptions
      .filter((asset) =>
        `${asset.symbol} ${asset.name}`.toLowerCase().includes(query)
      )
      .slice(0, 10);
  }, [assetOptions, assetQuery]);

  const favoriteSymbols = useMemo(
    () => new Set(favorites.map((favorite) => favorite.symbol)),
    [favorites]
  );

  const currentNickname = normalizeNickname(nicknameDraft);
  const canSaveNickname =
    availabilityStatus === "available" &&
    lastCheckedNickname === currentNickname &&
    currentNickname.length > 0;

  const checkNickname = async () => {
    if (!token || !currentNickname) return;
    setAvailabilityStatus("checking");
    try {
      const response = await apiClient.get("/api/profile/nickname-availability", {
        headers,
        params: { nickname: currentNickname },
      });
      setLastCheckedNickname(response.data.nickname);
      setAvailabilityStatus(response.data.available && response.data.valid ? "available" : "unavailable");
      setAvailabilityMessage(response.data.message);
    } catch (error) {
      setAvailabilityStatus("unavailable");
      setAvailabilityMessage(error?.response?.data?.detail || "닉네임 확인에 실패했습니다.");
    }
  };

  const saveNickname = async () => {
    if (!canSaveNickname) return;
    try {
      const response = await apiClient.patch(
        "/api/profile/nickname",
        { nickname: currentNickname },
        { headers }
      );
      const nextUser = response.data;
      updateUser(nextUser);
      setProfile((current) => ({ ...(current || {}), ...nextUser }));
      setStatusMessage("닉네임이 저장되었습니다. 이제 댓글을 작성할 수 있습니다.");
      setAvailabilityStatus("idle");
      setAvailabilityMessage("");
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "닉네임 저장에 실패했습니다.");
    }
  };

  const updatePreference = async (key, value) => {
    const nextPreferences = { ...preferences, [key]: value };
    setPreferences(nextPreferences);
    try {
      const response = await apiClient.put("/api/notifications/preferences", { [key]: value }, { headers });
      setPreferences({ ...defaultPreferences, ...response.data });
      setStatusMessage("수신 동의 설정이 저장되었습니다.");
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "수신 동의 설정 저장에 실패했습니다.");
    }
  };

  const reloadChannels = useCallback(async () => {
    try {
      const response = await apiClient.get("/api/notifications/channels", { headers });
      setChannels(Array.isArray(response.data) ? response.data : []);
    } catch {
      // 채널 재조회 실패는 화면 전체에 영향을 주지 않으므로 무시한다.
    }
  }, [headers]);

  const getChannel = (name) => channels.find((channel) => channel.channel === name);

  const requestTelegramCode = async () => {
    try {
      const response = await apiClient.post(
        "/api/notifications/channels/telegram/connect",
        { chat_id: telegramChatId },
        { headers }
      );
      setStatusMessage(response.data.message || "Telegram으로 확인 코드를 보냈습니다.");
      await reloadChannels();
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "Telegram 확인 코드를 보내지 못했습니다.");
    }
  };

  const verifyTelegram = async () => {
    try {
      await apiClient.post("/api/notifications/channels/telegram/verify", { code: telegramCode }, { headers });
      setStatusMessage("Telegram 채널을 연결했습니다.");
      setTelegramCode("");
      setTelegramChatId("");
      await reloadChannels();
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "Telegram 검증에 실패했습니다.");
    }
  };

  const disconnectTelegram = async () => {
    try {
      await apiClient.delete("/api/notifications/channels/telegram", { headers });
      setStatusMessage("Telegram 채널 연결을 해제했습니다.");
      await reloadChannels();
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "Telegram 연결 해제에 실패했습니다.");
    }
  };

  const requestEmailCode = async () => {
    try {
      const response = await apiClient.post(
        "/api/notifications/channels/email/verify",
        { email: emailAddress || profile?.email },
        { headers }
      );
      setEmailCode("");
      setStatusMessage(response.data.message || "Gmail로 확인 코드를 보냈습니다.");
      await reloadChannels();
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "Gmail 확인 코드를 보내지 못했습니다.");
    }
  };

  const confirmEmail = async () => {
    try {
      await apiClient.post(
        "/api/notifications/channels/email/confirm",
        { code: emailCode, email: emailAddress || profile?.email },
        { headers }
      );
      setStatusMessage("이메일 채널을 연결했습니다.");
      setEmailCode("");
      await reloadChannels();
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "이메일 검증에 실패했습니다.");
    }
  };

  const disconnectEmail = async () => {
    try {
      await apiClient.delete("/api/notifications/channels/email", { headers });
      setStatusMessage("이메일 채널 연결을 해제했습니다.");
      await reloadChannels();
    } catch (error) {
      setStatusMessage(error?.response?.data?.detail || "이메일 연결 해제에 실패했습니다.");
    }
  };

  if (!token) {
    return (
      <div className="mx-auto max-w-2xl py-16 text-center">
        <h1 className={PAGE_TITLE}>마이페이지</h1>
        <p className="mt-4 text-text-muted">프로필과 즐겨찾기 설정은 로그인 후 사용할 수 있습니다.</p>
        <Link to="/login" className={buttonClass({ className: "mt-6" })}>
          로그인
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl py-8">
      <div className="mb-8">
        <h1 className={PAGE_TITLE}>마이페이지</h1>
        <p className="mt-2 text-sm leading-6 text-text-muted">댓글 프로필, 관심 자산, 알림 수신 동의를 관리합니다.</p>
      </div>

      {statusMessage && (
        <Notice tone="plain" className="mb-5">
          {statusMessage}
        </Notice>
      )}

      {isLoading && (
        <Notice tone="plain" className="mb-5">
          <span className="text-text-muted">마이페이지 정보를 불러오는 중입니다...</span>
        </Notice>
      )}

      <div className="grid gap-5 lg:grid-cols-[1fr_1fr]">
        <Card as="section" className="p-5 sm:p-6">
          <div className="mb-4 flex items-center gap-2">
            <UserRound size={20} className="text-accent" />
            <h2 className={CARD_TITLE}>프로필</h2>
          </div>
          <div className="space-y-4">
            <div>
              <div className="text-xs font-semibold uppercase tracking-wide text-text-subtle">Google 계정</div>
              <div className="mt-1 break-all text-sm text-text">{profile?.email || user?.email}</div>
            </div>

            <label className="block text-sm font-medium text-text">
              닉네임
              <div className="mt-2 flex flex-col gap-2 sm:flex-row">
                <input
                  value={nicknameDraft}
                  onChange={(event) => setNicknameDraft(event.target.value)}
                  maxLength={40}
                  className={inputClass({ className: "flex-1 font-normal" })}
                />
                <Button variant="secondary" onClick={checkNickname} disabled={availabilityStatus === "checking"}>
                  중복 확인
                </Button>
                <Button onClick={saveNickname} disabled={!canSaveNickname}>
                  저장
                </Button>
              </div>
            </label>

            <div className="min-h-6 text-sm">
              {availabilityStatus === "available" && (
                <span className="inline-flex items-center gap-1 text-success">
                  <CheckCircle2 size={16} />
                  {availabilityMessage}
                </span>
              )}
              {availabilityStatus === "unavailable" && <span className="text-warning">{availabilityMessage}</span>}
              {availabilityStatus === "checking" && <span className="text-text-muted">확인 중입니다...</span>}
              {profile?.nickname_confirmed ? (
                <p className="mt-2 text-xs text-text-subtle">댓글 작성 프로필이 설정되어 있습니다.</p>
              ) : (
                <p className="mt-2 text-xs text-warning">닉네임을 저장해야 댓글을 작성할 수 있습니다.</p>
              )}
            </div>

            {nextPath && (
              <Link to={nextPath} className={buttonClass({ variant: "secondary" })}>
                이전 화면으로 돌아가기
              </Link>
            )}

            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
              <div className="text-sm font-medium text-text">화면 테마</div>
              <ThemeSwitch showLabels />
            </div>
          </div>
        </Card>

        <Card as="section" className="p-5 sm:p-6">
          <div className="mb-4 flex items-center gap-2">
            <Bell size={20} className="text-accent" />
            <h2 className={CARD_TITLE}>수신 동의</h2>
          </div>
          <p className="mb-4 text-sm leading-6 text-text-muted">
            체크를 해제하면 해당 채널의 알림 수신만 중지됩니다. 연결된 이메일이나 Telegram 정보는 유지됩니다.
          </p>
          {!canUseNotifications && (
            <Notice tone="warning" className="mb-4 flex flex-wrap items-center justify-between gap-2">
              <span>
                이메일·Telegram 외부 발송 알림은 <span className="font-semibold">PLUS 이상</span>에서 사용할 수 있습니다. 앱 내 알림은 모든 등급에서 제공됩니다.
              </span>
              <Link to="/pricing" className={buttonClass({ size: "sm" })}>
                플랜 업그레이드
              </Link>
            </Notice>
          )}
          <div className="space-y-4">
            <div role="group" aria-label="Telegram 알림" className={cardClass({ variant: "inset", className: "p-4" })}>
              <label className="flex items-center justify-between gap-3 text-sm font-medium text-text">
                <span className="inline-flex items-center gap-2">
                  <Smartphone size={16} className="text-text-muted" />
                  Telegram 수신
                </span>
                <input
                  type="checkbox"
                  checked={Boolean(preferences.telegram_enabled)}
                  onChange={(event) => updatePreference("telegram_enabled", event.target.checked)}
                  disabled={!canUseNotifications}
                  className="h-5 w-5 shrink-0 accent-accent disabled:cursor-not-allowed disabled:opacity-50"
                />
              </label>

              {!canUseNotifications ? (
                <p className="mt-3 text-xs leading-5 text-text-subtle">
                  PLUS 이상 구독 시 Telegram 채널을 연결하고 외부 알림을 받을 수 있습니다.
                </p>
              ) : getChannel("telegram")?.verified ? (
                <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border pt-3 text-xs">
                  <span className="inline-flex items-center gap-1 text-success">
                    <CheckCircle2 size={14} />
                    연결됨 · chat_id {maskDestination("telegram", getChannel("telegram")?.destination)}
                  </span>
                  <Button variant="danger" size="sm" onClick={disconnectTelegram}>
                    해제
                  </Button>
                </div>
              ) : (
                <div className="mt-3 space-y-2">
                  <p className="text-xs leading-5 text-text-muted">
                    봇과 먼저 대화를 시작한 뒤 <span className="font-semibold text-text">숫자 chat_id</span>를 입력하고 코드를 받으세요. 봇이 보낸 코드를 입력하면 연결됩니다.
                  </p>
                  <div className="flex flex-wrap gap-2">
                    <input
                      value={telegramChatId}
                      onChange={(event) => setTelegramChatId(event.target.value)}
                      placeholder="숫자 chat_id"
                      inputMode="numeric"
                      className={inputClass({ size: "sm", on: "inset", className: "flex-1 basis-28" })}
                    />
                    <Button variant="secondary" size="sm" onClick={requestTelegramCode} disabled={!telegramChatId}>
                      코드 받기
                    </Button>
                    <input
                      value={telegramCode}
                      onChange={(event) => setTelegramCode(event.target.value)}
                      placeholder="봇이 보낸 코드"
                      className={inputClass({ size: "sm", on: "inset", className: "flex-1 basis-28" })}
                    />
                    <Button size="sm" onClick={verifyTelegram} disabled={!telegramCode}>
                      확인
                    </Button>
                  </div>
                </div>
              )}
            </div>

            <div role="group" aria-label="Google Mail 알림" className={cardClass({ variant: "inset", className: "p-4" })}>
              <label className="flex items-center justify-between gap-3 text-sm font-medium text-text">
                <span className="inline-flex items-center gap-2">
                  <Mail size={16} className="text-text-muted" />
                  Google Mail 수신
                </span>
                <input
                  type="checkbox"
                  checked={Boolean(preferences.email_enabled)}
                  onChange={(event) => updatePreference("email_enabled", event.target.checked)}
                  disabled={!canUseNotifications}
                  className="h-5 w-5 shrink-0 accent-accent disabled:cursor-not-allowed disabled:opacity-50"
                />
              </label>

              {!canUseNotifications ? (
                <p className="mt-3 text-xs leading-5 text-text-subtle">
                  PLUS 이상 구독 시 Google Mail 채널을 연결하고 외부 알림을 받을 수 있습니다.
                </p>
              ) : getChannel("email")?.verified ? (
                <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border pt-3 text-xs">
                  <span className="inline-flex items-center gap-1 text-success">
                    <CheckCircle2 size={14} />
                    연결됨 · {maskDestination("email", getChannel("email")?.destination)}
                  </span>
                  <Button variant="danger" size="sm" onClick={disconnectEmail}>
                    해제
                  </Button>
                </div>
              ) : (
                <div className="mt-3 space-y-2">
                  <p className="text-xs leading-5 text-text-muted">
                    수신 이메일로 확인 코드가 Gmail을 통해 발송됩니다. 받은 코드를 입력해 검증하세요.
                  </p>
                  <div className="flex flex-wrap gap-2">
                    <input
                      value={emailAddress}
                      onChange={(event) => setEmailAddress(event.target.value)}
                      placeholder={profile?.email || "email@example.com"}
                      className={inputClass({ size: "sm", on: "inset", className: "flex-1 basis-28" })}
                    />
                    <Button variant="secondary" size="sm" onClick={requestEmailCode}>
                      코드 발급
                    </Button>
                    <input
                      value={emailCode}
                      onChange={(event) => setEmailCode(event.target.value)}
                      placeholder="Gmail 확인 코드"
                      className={inputClass({ size: "sm", on: "inset", className: "flex-1 basis-28" })}
                    />
                    <Button size="sm" onClick={confirmEmail} disabled={!emailCode}>
                      확인
                    </Button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </Card>
      </div>

      <Card as="section" className="mt-5 p-5 sm:p-6">
        <div className="mb-4 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Star size={20} className="text-star" fill="currentColor" />
            <h2 className={CARD_TITLE}>즐겨찾기 자산</h2>
          </div>
          {isSyncing && <span className="text-xs text-text-subtle">계정 즐겨찾기 동기화 중...</span>}
        </div>
        {syncError && <p className="mb-3 text-sm text-warning">{syncError}</p>}

        <div className="relative mb-5">
          <Search size={17} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-text-subtle" />
          <input
            value={assetQuery}
            onChange={(event) => setAssetQuery(event.target.value)}
            placeholder="티커나 자산명으로 검색"
            className={inputClass({ className: "w-full pl-9" })}
          />
        </div>

        <div className="mb-5 grid gap-2 md:grid-cols-2">
          {filteredAssets.map((asset) => {
            const alreadyFavorite = favoriteSymbols.has(asset.symbol);
            return (
              <div key={`${asset.categoryKey || "asset"}-${asset.symbol}`} className={cardClass({ variant: "inset", className: "flex items-center gap-3 p-3" })}>
                <div className="min-w-0 flex-1">
                  <div className="truncate text-sm font-semibold text-text">{asset.name}</div>
                  <div className="text-xs text-text-subtle">{formatTicker(asset.symbol)}</div>
                </div>
                <Button size="sm" onClick={() => addFavorite(asset)} disabled={alreadyFavorite} className="shrink-0">
                  {alreadyFavorite ? "추가됨" : "추가"}
                </Button>
              </div>
            );
          })}
        </div>

        {favorites.length === 0 ? (
          <div className={cardClass({ variant: "inset", className: "px-4 py-6 text-center text-sm text-text-muted" })}>
            아직 즐겨찾기 자산이 없습니다.
          </div>
        ) : (
          <div className="flex flex-wrap gap-2">
            {favorites.map((favorite) => (
              <span
                key={favorite.symbol}
                className="inline-flex items-center gap-2 rounded-full border border-border bg-surface-inset px-3 py-1.5 text-sm text-text"
              >
                {catalogStatus === "ready" && !byTicker[favorite.symbol] ? (
                  <span className="text-text-muted">
                    {favorite.name || formatTicker(favorite.symbol)}
                    <span className="ml-2 rounded border border-border bg-surface px-1.5 py-0.5 text-xs text-text-muted">제공 종료</span>
                  </span>
                ) : (
                  <Link to={`/detail/${encodeURIComponent(favorite.symbol)}`} className="hover:text-link">
                    {resolveAssetName(byTicker, favorite.symbol)}
                  </Link>
                )}
                <button
                  type="button"
                  onClick={() => removeFavorite(favorite.symbol)}
                  className="text-text-subtle hover:text-danger"
                  aria-label={`${favorite.symbol} 즐겨찾기 해제`}
                >
                  x
                </button>
              </span>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}
