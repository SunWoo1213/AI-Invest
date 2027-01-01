import React, { useState, useEffect, useMemo } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, Newspaper, Star } from 'lucide-react';
import useCatalogStore from '../store/catalogStore';
import useFavoriteStore from '../store/favoriteStore';
import { apiClient } from '../utils/apiClient';
import { pricesByTicker } from '../utils/constants';
import { buildFavoriteRows, buildIndexCells } from '../utils/homeRows';
import Card from '../components/ui/Card';
import PriceChange from '../components/ui/PriceChange';
import { PAGE_STATUS, SECTION_TITLE } from '../components/ui/styles';

const DIRECTION_LABEL = { rise: '상승', fall: '하락' };
const PILL_FILL = { rise: 'bg-rise-soft', fall: 'bg-fall-soft', flat: 'bg-surface-inset' };
const ROW_HOVER = 'transition-colors hover:bg-surface-inset focus-visible:-outline-offset-2';
const FAVORITE_ROW = 'flex min-w-0 items-center gap-3 px-4 py-3';
const NEWS_ROW = 'flex min-w-0 items-start gap-3 px-4 py-3';
const MUTED_NOTE = 'shrink-0 text-xs text-text-subtle';

function Change({ change, className = '' }) {
  const label = DIRECTION_LABEL[change.direction];
  return (
    <PriceChange direction={change.direction} className={className}>
      {label && <span className="sr-only">{label} </span>}
      {change.text}
    </PriceChange>
  );
}

function FavoriteRow({ row }) {
  const content = (
    <>
      <Star size={16} fill="currentColor" aria-hidden="true" className="shrink-0 text-star" />
      <span className="flex min-w-0 flex-1 flex-col">
        <span className={`truncate text-sm font-semibold ${row.retired ? 'text-text-muted' : 'text-text'}`}>{row.name}</span>
        {row.groupName && <span className="truncate text-xs text-text-subtle">{row.groupName}</span>}
      </span>
      {row.retired && <span className={MUTED_NOTE}>제공 종료</span>}
      {!row.retired && !row.priceText && <span className={MUTED_NOTE}>시세 없음</span>}
      {row.priceText && (
        <>
          <span className="shrink-0 text-right text-sm font-semibold tabular-nums text-text">{row.priceText}</span>
          {row.change ? (
            <Change
              change={row.change}
              className={`inline-block w-20 shrink-0 rounded-full px-2 py-1 text-right text-xs font-semibold ${PILL_FILL[row.change.direction]}`}
            />
          ) : (
            <span aria-hidden="true" className="w-20 shrink-0" />
          )}
        </>
      )}
    </>
  );

  return row.href ? (
    <Link to={row.href} className={`${FAVORITE_ROW} ${ROW_HOVER}`}>
      {content}
    </Link>
  ) : (
    <div className={FAVORITE_ROW}>{content}</div>
  );
}

function NewsRow({ item }) {
  const content = (
    <>
      <span className="min-w-0 flex-1">
        <span className="line-clamp-2 text-sm font-semibold leading-6 text-text">{item.title || item.link}</span>
        <span className="mt-1 block truncate text-xs text-text-subtle">
          {item.source || 'unknown'}
          {item.assetLabel && ` · ${item.assetLabel}`}
        </span>
      </span>
      {item.link && <ExternalLink size={15} aria-hidden="true" className="mt-1 shrink-0 text-text-subtle" />}
    </>
  );

  return item.link ? (
    <a href={item.link} target="_blank" rel="noreferrer" className={`${NEWS_ROW} ${ROW_HOVER}`}>
      {content}
    </a>
  ) : (
    <div className={NEWS_ROW}>{content}</div>
  );
}

export default function Home() {
  const [marketData, setMarketData] = useState(null);
  const [globalNews, setGlobalNews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const catalogStatus = useCatalogStore((state) => state.status);
  const catalogAssets = useCatalogStore((state) => state.assets);
  const byTicker = useCatalogStore((state) => state.byTicker);
  const groups = useCatalogStore((state) => state.groups);
  const favorites = useFavoriteStore((state) => state.favorites);
  const isSyncing = useFavoriteStore((state) => state.isSyncing);

  const indexCells = useMemo(
    () => buildIndexCells({ assets: catalogAssets, prices: marketData }),
    [catalogAssets, marketData]
  );
  const favoriteRows = useMemo(
    () => buildFavoriteRows({ favorites, byTicker, groups, prices: marketData, catalogStatus }),
    [favorites, byTicker, groups, marketData, catalogStatus]
  );
  const categoryChips = groups.filter((group) => group.menu);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [priceResult, newsResult] = await Promise.allSettled([
          apiClient.get('/api/market/prices'),
          apiClient.get('/api/market/news'),
        ]);

        if (priceResult.status !== 'fulfilled') {
          throw priceResult.reason;
        }

        const prices = pricesByTicker(priceResult.value.data);
        const newsPayload = newsResult.status === 'fulfilled' ? newsResult.value.data : {};
        const newsItems = Object.values(newsPayload || {})
          .flatMap((group) => Object.entries(group || {}))
          .flatMap(([label, payload]) =>
            (payload.items || []).map((item) => ({
              ...item,
              assetLabel: label,
              symbol: payload.symbol,
            }))
          )
          .filter((item) => item.title || item.link);
        const dedupedNews = Array.from(
          new Map(newsItems.map((item) => [item.link || `${item.assetLabel}:${item.title}`, item])).values()
        );
        setMarketData(prices);
        setGlobalNews(dedupedNews.slice(0, 8));
      } catch (error) {
        console.error('Failed to fetch market data:', error);
      } finally {
        setIsLoading(false);
      }
    };
    fetchData();
  }, []);

  if (isLoading || catalogStatus === 'loading') {
    return <div className={PAGE_STATUS}>Loading market data...</div>;
  }

  return (
    <div className="mx-auto max-w-screen-xl py-8">
      <h2 className={`mb-4 ${SECTION_TITLE}`}>주요 지수·환율</h2>
      {indexCells.length > 0 && (
        <Card className="overflow-hidden">
          <ul className="-mb-px -mr-px grid grid-cols-2 lg:grid-cols-4">
            {indexCells.map((cell) => (
              <li key={cell.ticker} className="min-w-0 border-b border-r border-border">
                <Link to={cell.href} className={`flex h-full min-w-0 flex-col gap-1 p-4 sm:p-5 ${ROW_HOVER}`}>
                  <span className="truncate text-xs font-semibold text-text-muted">{cell.name}</span>
                  {cell.priceText ? (
                    <span className="truncate text-xl font-bold tabular-nums tracking-tight text-text sm:text-2xl">
                      {cell.priceText}
                    </span>
                  ) : (
                    <span className="truncate text-sm text-text-subtle">시세 없음</span>
                  )}
                  {cell.change && <Change change={cell.change} className="text-sm font-semibold" />}
                </Link>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {categoryChips.length > 0 && (
        <nav aria-label="분야 바로가기" className="mt-4 flex flex-wrap gap-2">
          {categoryChips.map((group) => (
            <Link
              key={group.key}
              to={`/category/${group.key}`}
              className="rounded-full border border-border bg-surface px-3.5 py-1.5 text-sm font-semibold text-text-muted transition-colors hover:border-border-strong hover:text-text"
            >
              {group.menu}
            </Link>
          ))}
        </nav>
      )}

      <div className="mt-10 grid grid-cols-1 gap-x-6 gap-y-10 lg:grid-cols-2">
        <section className="min-w-0">
          <div className="mb-4 flex items-center gap-2">
            <Star size={20} fill="currentColor" aria-hidden="true" className="text-star" />
            <h2 className={SECTION_TITLE}>관심 종목</h2>
          </div>

          {favoriteRows.length > 0 ? (
            <Card className="overflow-hidden">
              <ul className="divide-y divide-border">
                {favoriteRows.map((row) => (
                  <li key={row.symbol}>
                    <FavoriteRow row={row} />
                  </li>
                ))}
              </ul>
            </Card>
          ) : isSyncing ? (
            <Card role="status" className="h-[4.5rem]">
              <span className="sr-only">관심 종목을 불러오는 중입니다.</span>
            </Card>
          ) : (
            <Card className="p-6 text-center text-sm leading-6 text-text-muted">
              관심 종목이 없습니다. 목록에서 별을 눌러 모아 보세요.
            </Card>
          )}
        </section>

        <section className="min-w-0">
          <div className="mb-4 flex items-center gap-2">
            <Newspaper size={20} aria-hidden="true" className="text-accent" />
            <h2 className={SECTION_TITLE}>세계 주요 글로벌 뉴스</h2>
          </div>

          {globalNews.length === 0 ? (
            <Card className="p-6 text-center text-text-muted">
              표시할 글로벌 뉴스가 없습니다.
            </Card>
          ) : (
            <Card className="overflow-hidden">
              <ul className="divide-y divide-border">
                {globalNews.map((item, index) => (
                  <li key={`${item.link || item.title}-${index}`}>
                    <NewsRow item={item} />
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </section>
      </div>
    </div>
  );
}
