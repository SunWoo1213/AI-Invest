import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ArrowRight, BarChart3 } from "lucide-react";

import useCatalogStore from "../store/catalogStore";
import { apiClient } from "../utils/apiClient";
import { getUiCategory } from "../utils/assetCategories";
import { pricesByTicker } from "../utils/constants";
import { formatChangeBadge, formatPrice, formatTicker } from "../utils/formatters";
import PriceChange from "../components/ui/PriceChange";
import { CARD_INTERACTIVE, CARD_TITLE, PAGE_STATUS, PAGE_TITLE, cardClass } from "../components/ui/styles";

const FALLBACK_META = {
  dashboardTitle: "전체 자산 대쉬보드",
  dashboardPath: "/category/macro",
  dashboardDescription: "관련 시장 데이터를 확인합니다.",
  category: "US_STOCK",
};

const snapshotMeta = (asset) =>
  asset?.snapshot
    ? {
        dashboardTitle: asset.snapshot.title,
        dashboardPath: `/category/${asset.snapshot.group}`,
        dashboardDescription: asset.snapshot.description,
        category: getUiCategory(asset.group, asset.ticker),
      }
    : FALLBACK_META;

const normalizeTicker = (value) => {
  try {
    return decodeURIComponent(String(value || "").trim());
  } catch {
    return String(value || "").trim();
  }
};

export default function MarketSnapshot() {
  const { ticker } = useParams();
  const assetTicker = normalizeTicker(ticker);
  const catalogStatus = useCatalogStore((state) => state.status);
  const asset = useCatalogStore((state) => state.byTicker[assetTicker]);
  const meta = snapshotMeta(asset);

  const [marketInfo, setMarketInfo] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchSnapshot = async () => {
      setIsLoading(true);
      try {
        const priceRes = await apiClient.get("/api/market/prices");
        setMarketInfo(pricesByTicker(priceRes.data)[assetTicker] ?? null);
      } catch (error) {
        console.error("Failed to load market snapshot:", error);
        setMarketInfo(null);
      } finally {
        setIsLoading(false);
      }
    };

    if (assetTicker) {
      fetchSnapshot();
    }
  }, [assetTicker]);

  const changeValue = marketInfo?.changePercent ?? marketInfo?.change_pct ?? 0;
  const badge = formatChangeBadge(changeValue);
  // USD/KRW(환율)은 전일 대비 등락을 표시하지 않는다(2026-06-10).
  const showChangeBadge = meta.category !== "FX" && assetTicker !== "KRW=X";

  if (isLoading || catalogStatus === "loading") {
    return <div className={PAGE_STATUS}>시세 데이터를 불러오는 중입니다...</div>;
  }

  if (!asset) {
    return (
      <div className={PAGE_STATUS}>
        {catalogStatus === "failed" ? "해당 자산의 시세 데이터가 없습니다." : "제공하지 않는 자산입니다."}
      </div>
    );
  }

  if (!marketInfo) {
    return <div className={PAGE_STATUS}>해당 자산의 시세 데이터가 없습니다.</div>;
  }

  return (
    <div className="mx-auto flex max-w-screen-md flex-col gap-8 py-8">
      <section>
        <div className="mb-2 text-sm font-semibold text-accent">현재 시세</div>
        <h1 className={PAGE_TITLE}>
          {asset.displayName}
          <span className="ml-2 align-middle text-base font-medium text-text-muted">({formatTicker(assetTicker)})</span>
        </h1>
        <div className="mt-3 flex flex-wrap items-end gap-x-4 gap-y-1">
          <span className="text-4xl font-extrabold tabular-nums tracking-tight text-text">{formatPrice(marketInfo.price, meta.category)}</span>
          {showChangeBadge && (
            <PriceChange direction={badge.direction} className="pb-1 text-xl font-bold">{badge.text}</PriceChange>
          )}
        </div>
      </section>

      <section>
        <Link
          to={meta.dashboardPath}
          className={cardClass({ className: `flex items-center justify-between gap-4 p-5 ${CARD_INTERACTIVE}` })}
        >
          <div className="flex items-center gap-4">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-accent-soft text-accent">
              <BarChart3 size={23} />
            </div>
            <div>
              <h2 className={CARD_TITLE}>{meta.dashboardTitle}</h2>
              <p className="mt-1 text-sm leading-6 text-text-muted">{meta.dashboardDescription}</p>
            </div>
          </div>
          <ArrowRight size={21} className="shrink-0 text-text-muted" />
        </Link>
      </section>
    </div>
  );
}
