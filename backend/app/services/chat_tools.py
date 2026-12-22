from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import quote

from ..core.cache import market_cache
from .asset_catalog import CATALOG


@dataclass(frozen=True)
class AssetCandidate:
    ticker: str
    name: str
    category: str
    route_type: str = "detail"
    score: float = 0.72

    @property
    def route(self) -> str:
        prefix = "/market" if self.route_type == "market" else "/detail"
        return f"{prefix}/{quote(self.ticker, safe='')}"


CATEGORY_ROUTES = {
    group.key: {"label": group.label, "route": f"/category/{group.key}", "keywords": list(group.keywords)}
    for group in CATALOG.groups
}

FEATURE_KEYWORDS = {
    "auth": ["로그인", "계정", "구글", "권한", "인증"],
    "report": ["리포트", "보고서", "분석", "ai", "AI", "요약"],
    "community": ["댓글", "토론", "종토방", "신고", "좋아요", "커뮤니티"],
    "favorite": ["즐겨찾기", "관심", "별", "favorite"],
    "market_summary": ["시장 요약", "오늘 시장", "뉴스", "일정", "캘린더", "시황"],
    "current_page": ["현재 화면", "이 화면", "여기", "현재 페이지"],
}

FINANCIAL_KEYWORDS = [
    "주식",
    "시장",
    "투자",
    "금융",
    "자산",
    "가격",
    "시세",
    "차트",
    "뉴스",
    "리포트",
    "보고서",
    "지수",
    "환율",
    "채권",
    "국채",
    "원자재",
    "코인",
    "암호화폐",
    "비트코인",
    "이더리움",
    "로그인",
    "댓글",
    "토론",
    "즐겨찾기",
    "삼성",
    "테슬라",
    "나스닥",
    "코스피",
    "s&p",
    "nasdaq",
    "kospi",
    "usd",
    "krw",
]

NON_FINANCIAL_HINTS = [
    "저녁",
    "먹을까",
    "요리",
    "날씨",
    "여행",
    "번역",
    "파이썬",
    "코딩",
    "게임",
    "역사",
    "연예",
]


def normalize_query(value: str) -> str:
    normalized = (value or "").strip().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def display_name_for_ticker(ticker: str) -> str:
    for candidate in _static_assets():
        if candidate.ticker.upper() == ticker.upper():
            return candidate.name
    return ticker


def is_financial_query(query: str) -> bool:
    normalized = normalize_query(query)
    if not normalized:
        return False
    if any(keyword.lower() in normalized for keyword in FINANCIAL_KEYWORDS):
        return True
    if re.search(r"\b\d{6}(\.ks|\.kq)?\b", normalized):
        return True
    for candidate in _static_assets():
        ticker = candidate.ticker.lower()
        if ticker in normalized or ticker.replace(".ks", "") in normalized:
            return True
    # Keep the financial gate aligned with entity resolution: any known asset
    # alias/name or category keyword counts as financial, so newly added
    # aliases (e.g. 네이버, 엘지엔솔, 브로드컴) are not rejected as off-topic.
    compact = normalized.replace(" ", "")
    for _candidate, aliases in _asset_aliases():
        for alias in aliases:
            alias_norm = normalize_query(alias)
            alias_compact = alias_norm.replace(" ", "")
            if alias_norm and (alias_norm in normalized or alias_compact in compact):
                return True
    return find_category(query) is not None


def detect_feature(query: str) -> str | None:
    normalized = normalize_query(query)
    for feature, keywords in FEATURE_KEYWORDS.items():
        if any(keyword.lower() in normalized for keyword in keywords):
            return feature
    return None


def find_category(query: str) -> dict | None:
    normalized = normalize_query(query).replace(" ", "")
    for category_key, payload in CATEGORY_ROUTES.items():
        if any(keyword.lower().replace(" ", "") in normalized for keyword in payload["keywords"]):
            return {"key": category_key, **payload}
    return None


def category_action(category: dict, confidence: float = 0.76) -> dict:
    return {
        "type": "navigate",
        "label": f"{category['label']} 목록 보기",
        "url": category["route"],
        "reason": f"{category['label']} 카테고리 요청으로 해석했습니다.",
        "confidence": confidence,
        "requires_auth": False,
    }


def action_for_asset(candidate: AssetCandidate, label_suffix: str = "보기", confidence: float | None = None) -> dict:
    label = f"{candidate.name} {'스냅샷' if candidate.route_type == 'market' else '상세'} {label_suffix}"
    return {
        "type": "navigate",
        "label": label,
        "url": candidate.route,
        "reason": f"{candidate.name}을(를) {candidate.ticker}로 해석했습니다.",
        "confidence": confidence if confidence is not None else candidate.score,
        "requires_auth": False,
    }


def login_action(reason: str = "로그인이 필요한 기능입니다.") -> dict:
    return {
        "type": "login",
        "label": "로그인하기",
        "url": "/login",
        "reason": reason,
        "confidence": 0.92,
        "requires_auth": True,
    }


def card_for_asset(candidate: AssetCandidate) -> dict:
    return {
        "type": "asset",
        "ticker": candidate.ticker,
        "name": candidate.name,
        "category": candidate.category,
        "route": candidate.route,
    }


def ambiguous_bond_candidates() -> list[AssetCandidate]:
    return [
        AssetCandidate("DGS10", display_name_for_ticker("DGS10"), "bonds", score=0.64),
        AssetCandidate("KTB_10Y", display_name_for_ticker("KTB_10Y"), "bonds", score=0.61),
    ]


def find_asset_candidates(query: str, limit: int = 5) -> list[AssetCandidate]:
    normalized = normalize_query(query)
    compact = normalized.replace(" ", "")
    candidates: dict[str, AssetCandidate] = {}

    for candidate, aliases in _asset_aliases():
        alias_match = False
        for alias in aliases:
            alias_norm = normalize_query(alias)
            alias_compact = alias_norm.replace(" ", "")
            if alias_norm and (alias_norm in normalized or alias_compact in compact):
                alias_match = True
                break

        ticker_norm = candidate.ticker.lower()
        direct_ticker = ticker_norm in normalized or ticker_norm.replace(".ks", "") in normalized
        if alias_match or direct_ticker:
            score = 0.92 if alias_match else 0.82
            candidates[candidate.ticker] = AssetCandidate(
                candidate.ticker,
                candidate.name,
                candidate.category,
                candidate.route_type,
                score=score,
            )

    for candidate in _cached_assets():
        label_norm = normalize_query(candidate.name)
        ticker_norm = candidate.ticker.lower()
        if label_norm in normalized or ticker_norm in normalized:
            candidates.setdefault(candidate.ticker, candidate)

    ticker_like = _extract_ticker_like(query)
    if ticker_like and ticker_like not in candidates:
        candidates[ticker_like] = AssetCandidate(ticker_like, ticker_like, "unknown", score=0.58)

    return sorted(candidates.values(), key=lambda item: item.score, reverse=True)[:limit]


def _extract_ticker_like(query: str) -> str | None:
    raw = (query or "").strip()
    upper = raw.upper()
    stock_code_match = re.search(r"\b(\d{6})(\.KS|\.KQ)?\b", upper)
    if stock_code_match:
        code, suffix = stock_code_match.groups()
        return f"{code}{suffix or '.KS'}"

    match = re.search(r"\b[A-Z]{1,5}(-USD)?\b", upper)
    if match:
        token = match.group(0)
        if token in {"AI", "USD", "KRW"}:
            return None
        return token
    return None


def _static_assets() -> list[AssetCandidate]:
    return [
        AssetCandidate(asset.ticker, asset.name, asset.group, "market" if asset.group == "macro" else "detail")
        for asset in CATALOG.in_group_order()
    ]


def _asset_aliases() -> list[tuple[AssetCandidate, list[str]]]:
    aliases = {asset.ticker: list(asset.aliases) for asset in CATALOG.assets}
    return [(candidate, [candidate.name, candidate.ticker, *aliases[candidate.ticker]]) for candidate in _static_assets()]


def _cached_assets() -> list[AssetCandidate]:
    candidates: list[AssetCandidate] = []
    for group_name, group in (market_cache.get("prices") or {}).items():
        if not isinstance(group, dict):
            continue
        for label, payload in group.items():
            if not isinstance(payload, dict) or not payload.get("symbol"):
                continue
            route_type = "market" if group_name == "macro" else "detail"
            candidates.append(
                AssetCandidate(
                    ticker=str(payload["symbol"]),
                    name=str(label),
                    category=str(group_name),
                    route_type=route_type,
                    score=0.7,
                )
            )
    return candidates
