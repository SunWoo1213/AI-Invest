import React, { useState, useEffect, useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Star } from 'lucide-react';
import useAuthStore from '../store/authStore';
import useCatalogStore from '../store/catalogStore';
import useFavoriteStore from '../store/favoriteStore';
import { apiClient } from '../utils/apiClient';
import { getUiCategory } from '../utils/assetCategories';
import { formatChangeBadge, formatMarketCap, formatPrice, formatTicker } from '../utils/formatters';
import { pricesByTicker, resolveAssetName } from '../utils/constants';
import Badge from '../components/ui/Badge';
import Card from '../components/ui/Card';
import PriceChange from '../components/ui/PriceChange';
import { CARD_INTERACTIVE, CARD_TITLE, PAGE_STATUS, PAGE_TITLE, cardClass } from '../components/ui/styles';

export default function CategoryView({ categoryKey }) {
  const [prices, setPrices] = useState({});
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();
  const { token } = useAuthStore();
  const { favorites, isFavorite, toggleFavorite, removeFavorite, isSyncing, syncError } = useFavoriteStore();
  const catalogStatus = useCatalogStore((state) => state.status);
  const catalogAssets = useCatalogStore((state) => state.assets);
  const byTicker = useCatalogStore((state) => state.byTicker);
  const group = useCatalogStore((state) => state.groups.find((item) => item.key === categoryKey));
  const title = group?.title ?? 'Assets';

  useEffect(() => {
    const fetchData = async () => {
      setIsLoading(true);
      try {
        const response = await apiClient.get('/api/market/prices');
        setPrices(pricesByTicker(response.data));
      } catch (error) {
        console.error(`Failed to fetch ${categoryKey} data:`, error);
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, [categoryKey]);

  const items = useMemo(
    () =>
      catalogAssets
        .filter((asset) => asset.group === categoryKey && prices[asset.ticker])
        .map((asset) => ({ ...prices[asset.ticker], displayName: asset.displayName }))
        .sort((a, b) => (b.marketCap || 0) - (a.marketCap || 0)),
    [catalogAssets, categoryKey, prices]
  );

  if (isLoading || catalogStatus === 'loading') {
    return <div className={PAGE_STATUS}>Loading {title}...</div>;
  }

  return (
    <div className="mx-auto max-w-screen-xl py-8">
      <h1 className={`mb-6 ${PAGE_TITLE}`}>{title}</h1>
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_280px]">
        <div className="flex flex-col gap-3">
          {items.map((data) => {
            const uiCategory = getUiCategory(categoryKey, data.symbol);
            const changeValue = data.changePercent ?? data.change_pct ?? 0;
            const badge = formatChangeBadge(changeValue);
            // USD/KRW(환율)은 전일 대비 등락을 표시하지 않는다(2026-06-10).
            const showChange = data.symbol !== 'KRW=X';
            const marketCap = Number(data.marketCap ?? 0);
            const isMacro = marketCap <= 0 || uiCategory === 'US_BOND' || uiCategory === 'COMMODITY';
            const displayName = data.displayName;
            const favorited = isFavorite(data.symbol);

            return (
              <Card
                key={data.symbol}
                onClick={() => navigate(`/detail/${encodeURIComponent(data.symbol)}`)}
                className={`flex cursor-pointer items-center gap-3 p-4 sm:gap-4 ${CARD_INTERACTIVE}`}
              >
                <div className="flex min-w-0 flex-1 flex-col">
                  <h3 className="truncate text-base font-bold text-text sm:text-lg">
                    {displayName}
                  </h3>
                  <span className="text-sm text-text-muted">{formatTicker(data.symbol)}</span>
                </div>

                <div className="flex shrink-0 flex-col items-end sm:min-w-[8rem]">
                  <div className="text-base font-bold tabular-nums text-text sm:text-lg">
                    {formatPrice(data.price, uiCategory)}
                  </div>
                  {showChange && (
                    <PriceChange as="div" direction={badge.direction} className="text-sm font-semibold">
                      {badge.text}
                    </PriceChange>
                  )}
                  {isMacro ? (
                    <Badge className="mt-1">
                      거시 지표
                    </Badge>
                  ) : (
                    <div className="mt-1 text-xs tabular-nums text-text-muted">
                      {formatMarketCap(marketCap, uiCategory)}
                    </div>
                  )}
                </div>

                <button
                  type="button"
                  aria-pressed={favorited}
                  title={favorited ? '즐겨찾기 해제' : '즐겨찾기 추가'}
                  onClick={(event) => {
                    event.stopPropagation();
                    toggleFavorite({
                      symbol: data.symbol,
                      name: displayName,
                      categoryKey,
                    });
                  }}
                  className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg border transition-colors ${
                    favorited
                      ? 'border-star/60 bg-star/10 text-star'
                      : 'border-border text-text-subtle hover:border-star/60 hover:text-star'
                  }`}
                >
                  <Star size={19} fill={favorited ? 'currentColor' : 'none'} />
                </button>
              </Card>
            );
          })}
        </div>

        <Card as="aside" className="self-start p-4 lg:sticky lg:top-6">
          <div className="mb-3 flex items-center gap-2">
            <Star size={18} className="text-star" fill="currentColor" />
            <h3 className={CARD_TITLE}>즐겨찾기</h3>
          </div>

          {token && (
            <div className={cardClass({ variant: 'inset', className: 'mb-3 p-3 text-xs text-text-muted' })}>
              <div>{isSyncing ? '계정 즐겨찾기 동기화 중...' : '계정 즐겨찾기와 동기화됩니다.'}</div>
              {syncError && <div className="mt-1 text-warning">{syncError}</div>}
              <Link to="/mypage" className="mt-2 inline-flex font-semibold text-link hover:underline">
                알림 설정
              </Link>
            </div>
          )}

          {favorites.length === 0 ? (
            <p className="py-6 text-sm leading-6 text-text-muted">
              자산 오른쪽 별을 눌러 관심 자산을 모아보세요.
            </p>
          ) : (
            <div className="flex flex-col gap-2">
              {favorites.map((favorite) => (
                <div
                  key={favorite.symbol}
                  className={cardClass({ variant: 'inset', className: 'group flex items-center gap-2 p-3 transition-colors hover:border-border-strong' })}
                >
                  {byTicker[favorite.symbol] ? (
                    <button
                      type="button"
                      onClick={() => navigate(`/detail/${encodeURIComponent(favorite.symbol)}`)}
                      className="min-w-0 flex-1 text-left"
                    >
                      <div className="truncate text-sm font-semibold text-text">
                        {resolveAssetName(byTicker, favorite.symbol)}
                      </div>
                      <div className="mt-0.5 text-xs text-text-subtle">{formatTicker(favorite.symbol)}</div>
                    </button>
                  ) : (
                    <div className="min-w-0 flex-1">
                      <div className="truncate text-sm font-semibold text-text-muted">
                        {favorite.name || formatTicker(favorite.symbol)}
                      </div>
                      <div className="mt-0.5 text-xs text-text-subtle">제공 종료</div>
                    </div>
                  )}
                  <button
                    type="button"
                    title="즐겨찾기 해제"
                    onClick={() => removeFavorite(favorite.symbol)}
                    className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-star transition-colors hover:bg-surface-raised"
                  >
                    <Star size={16} fill="currentColor" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
