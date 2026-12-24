from __future__ import annotations

import tomllib
from collections import Counter
from collections.abc import Hashable, Iterable
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Asset, AssetCategory

CATALOG_PATH = Path(__file__).resolve().parent.parent / "catalog" / "assets.toml"

PriceCategory = Literal["INDEX", "FX", "STOCK_US", "STOCK_KR", "US_BOND", "KR_BOND", "COMMODITY", "CRYPTO"]


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class CatalogGroup(_Frozen):
    key: str
    label: str
    keywords: tuple[str, ...] = ()
    menu: str | None = None
    title: str | None = None


class CatalogSnapshot(_Frozen):
    group: str
    title: str
    description: str


class CatalogAsset(_Frozen):
    ticker: str
    label: str
    name: str
    kind: AssetCategory
    price_category: PriceCategory
    group: str
    listed: bool
    home: int = 0
    news: bool = False
    news_symbol: str | None = None
    aliases: tuple[str, ...] = ()
    display_name: str | None = None
    snapshot: CatalogSnapshot | None = None


def _duplicates(values: Iterable[Hashable]) -> list[Hashable]:
    return [value for value, count in Counter(values).items() if count > 1]


class AssetCatalog(_Frozen):
    groups: tuple[CatalogGroup, ...]
    assets: tuple[CatalogAsset, ...]

    @model_validator(mode="after")
    def _check(self) -> AssetCatalog:
        group_keys = [group.key for group in self.groups]
        checks = {
            "duplicate group key": _duplicates(group_keys),
            "duplicate ticker": _duplicates(asset.ticker for asset in self.assets),
            "duplicate label": _duplicates(asset.label for asset in self.assets),
            "duplicate alias": _duplicates(
                alias for asset in self.assets for alias in {a.strip().lower() for a in asset.aliases}
            ),
            "duplicate home position": _duplicates(asset.home for asset in self.assets if asset.home),
            "unknown group": [asset.group for asset in self.assets if asset.group not in group_keys],
            "unknown snapshot group": [
                asset.snapshot.group for asset in self.assets if asset.snapshot and asset.snapshot.group not in group_keys
            ],
            "news_symbol without news": [asset.ticker for asset in self.assets if asset.news_symbol and not asset.news],
        }
        problems = [f"{name}: {found}" for name, found in checks.items() if found]
        if problems:
            raise ValueError("; ".join(problems))
        return self

    @property
    def provided(self) -> tuple[CatalogAsset, ...]:
        return tuple(asset for asset in self.assets if asset.listed)

    def provided_groups(self) -> list[CatalogGroup]:
        keys = {asset.group for asset in self.provided}
        return [group for group in self.groups if group.key in keys]

    def get(self, ticker: str) -> CatalogAsset | None:
        return next((asset for asset in self.provided if asset.ticker == ticker), None)

    def find(self, key: str) -> CatalogAsset | None:
        return next((asset for asset in self.provided if key in (asset.ticker, asset.label)), None)

    def in_group_order(self) -> list[CatalogAsset]:
        return [asset for group in self.groups for asset in self.provided if asset.group == group.key]


def load_catalog(path: Path = CATALOG_PATH) -> AssetCatalog:
    with path.open("rb") as file:
        return AssetCatalog.model_validate(tomllib.load(file))


CATALOG = load_catalog()


async def _asset_row(db: AsyncSession, ticker: str) -> Asset | None:
    result = await db.execute(select(Asset).where(Asset.ticker == ticker))
    return result.scalar_one_or_none()


async def get_or_create_asset(db: AsyncSession, ticker: str) -> Asset | None:
    entry = CATALOG.get(ticker)
    if entry is None:
        return None

    existing = await _asset_row(db, ticker)
    if existing is not None:
        return existing

    asset = Asset(ticker=entry.ticker, name=entry.label, category=entry.kind)
    try:
        async with db.begin_nested():
            db.add(asset)
    except IntegrityError:
        return await _asset_row(db, ticker)
    return asset
