import React, { useState, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { ExternalLink, Newspaper } from 'lucide-react';
import useCatalogStore from '../store/catalogStore';
import { apiClient } from '../utils/apiClient';
import { getUiCategory } from '../utils/assetCategories';
import { pricesByTicker } from '../utils/constants';
import { formatPrice, formatPercent } from '../utils/formatters';
import Card from '../components/ui/Card';
import PriceChange from '../components/ui/PriceChange';
import { CARD_INTERACTIVE, PAGE_STATUS, SECTION_TITLE, cardClass } from '../components/ui/styles';

export default function Home() {
  const [marketData, setMarketData] = useState(null);
  const [globalNews, setGlobalNews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const navigate = useNavigate();
  const catalogStatus = useCatalogStore((state) => state.status);
  const catalogAssets = useCatalogStore((state) => state.assets);
  const homeAssets = useMemo(
    () => catalogAssets.filter((asset) => asset.home).sort((a, b) => a.home - b.home),
    [catalogAssets]
  );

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
      <div className="grid grid-cols-1 gap-3 md:grid-cols-2 md:gap-4">
        {homeAssets.map(({ ticker, name, group }) => {
          const data = marketData ? marketData[ticker] : null;
          if (!data) return null;

          const category = getUiCategory(group, ticker);
          const isPositive = data.change_pct >= 0;
          const direction = isPositive ? 'rise' : 'fall';

          return (
            <Card
              key={ticker}
              onClick={() => navigate(`/market/${encodeURIComponent(ticker)}`)}
              className={`flex cursor-pointer items-center justify-between gap-3 p-5 ${CARD_INTERACTIVE}`}
            >
              <div className="min-w-0">
                <h3 className="text-sm font-semibold text-text-muted">{name}</h3>
                <div className="mt-1 text-2xl font-bold tabular-nums tracking-tight text-text">
                  {formatPrice(data.price, category)}
                </div>
              </div>
              {/* USD/KRW(환율)은 전일 대비 등락을 표시하지 않는다(2026-06-10). */}
              {category !== 'FX' && (
                <PriceChange as="div" direction={direction} className="text-lg font-bold">
                  {formatPercent(data.change_pct)}
                </PriceChange>
              )}
            </Card>
          );
        })}
      </div>

      <section className="mt-10">
        <div className="mb-4 flex items-center gap-2">
          <Newspaper size={20} className="text-accent" />
          <h2 className={SECTION_TITLE}>세계 주요 글로벌 뉴스</h2>
        </div>

        {globalNews.length === 0 ? (
          <Card className="p-6 text-center text-text-muted">
            표시할 글로벌 뉴스가 없습니다.
          </Card>
        ) : (
          <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {globalNews.map((item, index) => (
              <a
                key={`${item.link || item.title}-${index}`}
                href={item.link || '#'}
                target="_blank"
                rel="noreferrer"
                className={cardClass({ className: `block p-4 ${CARD_INTERACTIVE}` })}
              >
                <div className="mb-2 flex items-start justify-between gap-3">
                  <h3 className="line-clamp-2 text-sm font-semibold leading-6 text-text">{item.title}</h3>
                  {item.link && <ExternalLink size={15} className="mt-1 shrink-0 text-text-subtle" />}
                </div>
                <div className="flex flex-wrap gap-2 text-xs text-text-subtle">
                  <span>{item.source || 'unknown'}</span>
                  {item.assetLabel && <span>· {item.assetLabel}</span>}
                </div>
              </a>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
