from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime
from typing import Any

from ..core.cache import market_cache
from ..core.config import settings
from ..core.log_sanitizer import error_label, redact_secrets
from .asset_catalog import CATALOG

try:
    from app.services.demo_market_data import (
        is_live_market_ticker,
        mock_latest_context,
        mock_news_items,
        mock_price_payload,
    )
    from app.services.macro_service import fetch_commodity_data, fetch_kr_bond_data, fetch_us_bond_data
    from app.services.price_providers import (
        fetch_latest_provider_context,
        fetch_market_news_items,
        fetch_market_snapshot,
    )
except ModuleNotFoundError:
    from .demo_market_data import is_live_market_ticker, mock_latest_context, mock_news_items, mock_price_payload
    from .macro_service import fetch_commodity_data, fetch_kr_bond_data, fetch_us_bond_data
    from .price_providers import fetch_latest_provider_context, fetch_market_news_items, fetch_market_snapshot

logger = logging.getLogger(__name__)


def _coerce_normalized_payload(payload: dict[str, Any] | None) -> dict[str, Any]:
    payload = payload or {}
    current_price = payload.get("currentPrice", payload.get("price", 0))
    change_percent = payload.get("changePercent", payload.get("change_pct", 0))
    history_prices = payload.get("history_prices", [])
    market_cap = payload.get("marketCap", 0)

    if not isinstance(history_prices, list):
        history_prices = []

    safe_history: list[float] = []
    for value in history_prices:
        try:
            safe_history.append(float(value))
        except (TypeError, ValueError):
            continue

    return {
        "currentPrice": float(current_price or 0),
        "changePercent": float(change_percent or 0),
        "history_prices": safe_history,
        "marketCap": float(market_cap or 0),
    }


def _to_frontend_shape(normalized: dict[str, Any]) -> dict[str, Any]:
    # Keep backward-compatible keys while exposing normalized keys.
    return {
        "price": normalized["currentPrice"],
        "change_pct": normalized["changePercent"],
        "history_prices": normalized["history_prices"],
        "marketCap": normalized["marketCap"],
        "currentPrice": normalized["currentPrice"],
        "changePercent": normalized["changePercent"],
    }


async def fetch_asset_data(ticker: str, category: str) -> dict[str, Any]:
    if not is_live_market_ticker(ticker):
        return _coerce_normalized_payload(mock_price_payload(ticker, category))

    if category == "COMMODITY":
        raw = await fetch_commodity_data(ticker)
    elif category == "KR_BOND":
        raw = await fetch_kr_bond_data(ticker)
    elif category == "US_BOND":
        raw = await fetch_us_bond_data(ticker)
    else:
        raw = await fetch_market_snapshot(ticker, category)

    return _coerce_normalized_payload(raw)


def _latest_context_ttl_seconds() -> int:
    # Configurable via MARKET_LATEST_CONTEXT_TTL_MINUTES; read at call time so
    # the cadence reflects the current environment without code changes.
    return settings.MARKET_LATEST_CONTEXT_TTL_MINUTES * 60


LATEST_CONTEXT_FORCE_REFRESH_COOLDOWN_SECONDS = 300


def _fetched_within(payload: dict[str, Any] | None, now: datetime, seconds: float) -> bool:
    if not payload:
        return False
    fetched_at_raw = payload.get("fetched_at")
    if not fetched_at_raw:
        return False
    try:
        fetched_at = datetime.fromisoformat(str(fetched_at_raw))
    except ValueError:
        return False
    if fetched_at.tzinfo is None:
        fetched_at = fetched_at.replace(tzinfo=UTC)
    return (now - fetched_at).total_seconds() < seconds


async def fetch_latest_asset_context(ticker: str, *, force_refresh: bool = False) -> dict[str, Any]:
    asset_ticker = (ticker or "").strip()
    now = datetime.now(UTC)
    cache_bucket = market_cache.setdefault("latest_context", {})
    cached = cache_bucket.get(asset_ticker)
    window = LATEST_CONTEXT_FORCE_REFRESH_COOLDOWN_SECONDS if force_refresh else _latest_context_ttl_seconds()
    if _fetched_within(cached, now, window):
        return cached

    symbol = NEWS_SYMBOLS.get(asset_ticker.upper(), asset_ticker)
    if not is_live_market_ticker(asset_ticker):
        # mock은 티커만으로 결정되므로 캐시하지 않는다. 임의 문자열 요청으로 캐시가 커지지 않게 한다.
        return mock_latest_context(asset_ticker, symbol)

    try:
        fetched = await asyncio.wait_for(
            fetch_latest_provider_context(symbol),
            timeout=8,
        )
        source_status = "fresh"
    except Exception as exc:
        fetched = {"news": [], "events": []}
        source_status = f"failed: {error_label(exc)}"

    payload = {
        "ticker": asset_ticker,
        "symbol": symbol,
        "fetched_at": now.isoformat(),
        "ttl_seconds": _latest_context_ttl_seconds(),
        "source": "multi-provider",
        "source_status": source_status,
        "news": fetched.get("news", []),
        "events": fetched.get("events", []),
    }
    cache_bucket[asset_ticker] = payload
    market_cache.setdefault("last_updated", {}).setdefault("latest_context", {})[asset_ticker] = now.isoformat()
    return payload


def _price_groups() -> dict[str, dict[str, dict[str, str]]]:
    groups: dict[str, dict[str, dict[str, str]]] = {group.key: {} for group in CATALOG.provided_groups()}
    for asset in CATALOG.provided:
        groups[asset.group][asset.label] = {"ticker": asset.ticker, "category": asset.price_category}
    return groups


def _news_groups() -> dict[str, dict[str, str]]:
    groups: dict[str, dict[str, str]] = {group.key: {} for group in CATALOG.provided_groups()}
    for asset in CATALOG.provided:
        if asset.news:
            key = asset.ticker if asset.news_symbol else asset.label
            groups[asset.group][key] = asset.news_symbol or asset.ticker
    return {group_name: tickers for group_name, tickers in groups.items() if tickers}


PRICE_CACHE_ASSET_GROUPS = _price_groups()
NEWS_ASSET_GROUPS = _news_groups()
NEWS_SYMBOLS = {asset.ticker: asset.news_symbol for asset in CATALOG.provided if asset.news_symbol}


async def ensure_price_cache_for_ticker(ticker: str) -> dict[str, Any] | None:
    """Populate one cached price payload when a scheduled report beats warm-up."""
    asset_ticker = (ticker or "").strip().upper()
    if not asset_ticker:
        return None

    for group_name, assets in PRICE_CACHE_ASSET_GROUPS.items():
        for label, payload in assets.items():
            if payload["ticker"].upper() != asset_ticker:
                continue

            existing = (market_cache.get("prices") or {}).get(group_name, {}).get(label)
            if existing:
                return existing

            try:
                normalized = await asyncio.wait_for(
                    fetch_asset_data(payload["ticker"], payload["category"]),
                    timeout=settings.MARKET_PRICE_FETCH_TIMEOUT_SECONDS,
                )
            except TimeoutError:
                logger.warning(
                    "[ensure_price_cache_for_ticker] %s failed: timeout after %ss",
                    f"{label}({asset_ticker}, {payload['category']})",
                    settings.MARKET_PRICE_FETCH_TIMEOUT_SECONDS,
                )
                return None
            except Exception as exc:
                logger.warning("[ensure_price_cache_for_ticker] %s failed: %s", f"{label}({asset_ticker}, {payload['category']})", redact_secrets(repr(exc)))
                return None

            cached_payload = {"symbol": payload["ticker"], **_to_frontend_shape(normalized)}
            market_cache.setdefault("prices", {}).setdefault(group_name, {})[label] = cached_payload
            market_cache.setdefault("last_updated", {})["prices"] = datetime.now(UTC).isoformat()
            return cached_payload

    return None


def _carry_forward_price_payload(group_name: str, label: str, ticker: str) -> dict[str, Any]:
    # 수집 실패(timeout/예외) 시에도 라벨을 유지하기 위한 폴백.
    # 직전 유효 캐시값을 이어 쓰고(가격 stale 유지 철학과 동일), 콜드 스타트로
    # 직전 값이 없으면 0 placeholder를 둔다. 라벨을 누락하면 프론트가 카드를
    # 통째로 제거(Home.jsx `if (!data) return null`)하므로, 카드 자체를 지키기 위함이다.
    existing = (market_cache.get("prices") or {}).get(group_name, {}).get(label)
    if existing:
        return existing
    return {"symbol": ticker, **_to_frontend_shape(_coerce_normalized_payload(None))}


async def _collect_prices_group(
    group_name: str, assets: dict[str, dict[str, str]]
) -> tuple[str, dict[str, Any]]:
    results: dict[str, Any] = {}

    async def collect_one(label: str, payload: dict[str, str]) -> None:
        ticker = payload["ticker"]
        category = payload["category"]
        try:
            timeout_seconds = settings.MARKET_PRICE_FETCH_TIMEOUT_SECONDS
            normalized = await asyncio.wait_for(fetch_asset_data(ticker, category), timeout=timeout_seconds)
            results[label] = {"symbol": ticker, **_to_frontend_shape(normalized)}
        except TimeoutError:
            logger.warning(
                "[update_prices_task] %s failed: timeout after %ss",
                f"{label}({ticker}, {category})",
                settings.MARKET_PRICE_FETCH_TIMEOUT_SECONDS,
            )
            results[label] = _carry_forward_price_payload(group_name, label, ticker)
        except Exception as exc:
            logger.warning("[update_prices_task] %s failed: %s", f"{label}({ticker}, {category})", redact_secrets(repr(exc)))
            results[label] = _carry_forward_price_payload(group_name, label, ticker)

    await asyncio.gather(*(collect_one(label, payload) for label, payload in assets.items()))
    return group_name, results


async def _collect_news_group(group_name: str, tickers: dict[str, str]) -> tuple[str, dict[str, Any]]:
    results: dict[str, Any] = {}

    async def collect_one(label: str, symbol: str) -> None:
        try:
            if not is_live_market_ticker(label) and not is_live_market_ticker(symbol):
                results[label] = {"symbol": symbol, "items": mock_news_items(symbol)}
                return

            timeout_seconds = settings.MARKET_NEWS_FETCH_TIMEOUT_SECONDS
            news_data = await asyncio.wait_for(fetch_market_news_items(symbol), timeout=timeout_seconds)
            results[label] = {"symbol": symbol, "items": news_data}
        except TimeoutError:
            logger.warning(
                "[update_news_task] %s failed: timeout after %ss",
                f"{label}({symbol})",
                settings.MARKET_NEWS_FETCH_TIMEOUT_SECONDS,
            )
        except Exception as exc:
            logger.warning("[update_news_task] %s failed: %s", f"{label}({symbol})", redact_secrets(repr(exc)))

    await asyncio.gather(*(collect_one(label, symbol) for label, symbol in tickers.items()))
    return group_name, results


async def update_prices_task() -> None:
    grouped = await asyncio.gather(
        *(_collect_prices_group(group_name, assets) for group_name, assets in PRICE_CACHE_ASSET_GROUPS.items())
    )
    market_cache["prices"] = {group_name: data for group_name, data in grouped}
    market_cache["last_updated"]["prices"] = datetime.now(UTC).isoformat()
    logger.info("[update_prices_task] cache updated")


async def update_news_task() -> None:
    grouped = await asyncio.gather(
        *(_collect_news_group(group_name, tickers) for group_name, tickers in NEWS_ASSET_GROUPS.items())
    )
    market_cache["news"] = {group_name: data for group_name, data in grouped}
    market_cache["last_updated"]["news"] = datetime.now(UTC).isoformat()
    logger.info("[update_news_task] cache updated")
