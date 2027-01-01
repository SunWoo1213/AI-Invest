import { getUiCategory } from "./assetCategories";
import { formatChangeBadge, formatPrice, formatTicker } from "./formatters";

const quoteOf = (prices, ticker, groupKey) => {
  const info = prices?.[ticker];
  if (!info || !(Number(info.price) > 0)) return { priceText: null, change: null };

  return {
    priceText: formatPrice(info.price, getUiCategory(groupKey, ticker)),
    // USD/KRW(환율)은 전일 대비 등락을 표시하지 않는다(2026-06-10).
    change: ticker === "KRW=X" || info.change_pct == null ? null : formatChangeBadge(info.change_pct),
  };
};

const uniqueBySymbol = (favorites) => [...new Map(favorites.map((favorite) => [favorite.symbol, favorite])).values()];

export const buildIndexCells = ({ assets, prices }) =>
  (assets ?? [])
    .filter((asset) => asset.home)
    .sort((a, b) => a.home - b.home)
    .map((asset) => ({
      ticker: asset.ticker,
      name: asset.name,
      href: `/market/${encodeURIComponent(asset.ticker)}`,
      ...quoteOf(prices, asset.ticker, asset.group),
    }));

export const buildFavoriteRows = ({ favorites, byTicker, groups, prices, catalogStatus }) =>
  uniqueBySymbol(favorites ?? []).map((favorite) => {
    const { symbol } = favorite;
    const asset = Object.hasOwn(byTicker ?? {}, symbol) ? byTicker[symbol] : undefined;
    const storedName = favorite.name || formatTicker(symbol);

    if (!asset && catalogStatus === "ready") {
      return { symbol, name: storedName, groupName: null, href: null, retired: true, priceText: null, change: null };
    }

    const group = asset && (groups ?? []).find((item) => item.key === asset.group);

    return {
      symbol,
      name: asset?.displayName ?? storedName,
      groupName: group ? (group.menu ?? group.label) : null,
      href: `/detail/${encodeURIComponent(symbol)}`,
      retired: false,
      ...quoteOf(prices, symbol, asset?.group ?? favorite.categoryKey),
    };
  });
