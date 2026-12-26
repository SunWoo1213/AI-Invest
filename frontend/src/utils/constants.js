import { formatTicker } from "./formatters";

export const resolveAssetName = (byTicker, ticker) => byTicker[ticker]?.displayName ?? formatTicker(ticker);

export const pricesByTicker = (payload) =>
  Object.fromEntries(
    Object.values(payload || {}).flatMap((group) => Object.values(group || {}).map((info) => [info.symbol, info]))
  );
