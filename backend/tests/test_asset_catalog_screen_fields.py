import pytest
from httpx import ASGITransport, AsyncClient
from pydantic import ValidationError

from app import main
from app.services.asset_catalog import load_catalog

GROUPS = """
[[groups]]
key = "kr"
label = "한국"
menu = "한국 주식"
title = "KR"

[[groups]]
key = "coin"
label = "코인"
"""


def asset_toml(ticker, group="kr", listed=True, extra=""):
    return f"""
[[assets]]
ticker = "{ticker}"
label = "{ticker} label"
name = "{ticker} 이름"
kind = "STOCK_KR"
price_category = "STOCK_KR"
group = "{group}"
listed = {"true" if listed else "false"}
{extra}
"""


def write_catalog(tmp_path, body):
    path = tmp_path / "assets.toml"
    path.write_text(GROUPS + body, encoding="utf-8")
    return path


async def get_catalog():
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        response = await client.get("/api/market/catalog")
    assert response.status_code == 200
    return response.json()


@pytest.mark.asyncio
async def test_shipped_catalogue_serves_the_menu_titles_and_snapshot_cards_the_screens_show():
    body = await get_catalog()

    groups = {group["key"]: (group["menu"], group["title"]) for group in body["groups"]}
    assert groups == {
        "macro": (None, "주요 지표/환율"),
        "us_top10": ("미국 주식", "US TOP 10"),
        "kr_top10": ("한국 주식", "KR TOP 10"),
        "bonds": ("채권", "Bonds"),
        "commodities": ("원자재", "Commodities"),
        "cryptos": ("암호화폐", "Cryptos"),
    }
    assets = {asset["ticker"]: asset for asset in body["assets"]}
    assert assets["KRW=X"]["display_name"] == "USD/KRW"
    assert assets["DGS10"]["display_name"] == "US 10Y Treasury Yield"
    assert "display_name" not in assets["XAU"]
    assert {ticker: asset["snapshot"]["group"] for ticker, asset in assets.items() if "snapshot" in asset} == {
        "^GSPC": "us_top10",
        "^IXIC": "us_top10",
        "KRW=X": "macro",
        "^KS11": "kr_top10",
    }


def test_loader_rejects_a_snapshot_that_points_at_an_unknown_group(tmp_path):
    snapshot = 'snapshot = { group = "nowhere", title = "t", description = "d" }'
    with pytest.raises(ValidationError, match="unknown snapshot group"):
        load_catalog(write_catalog(tmp_path, asset_toml("005930.KS", extra=snapshot)))


def test_loader_rejects_a_snapshot_with_a_missing_part(tmp_path):
    snapshot = 'snapshot = { group = "kr", title = "t" }'
    with pytest.raises(ValidationError, match="description"):
        load_catalog(write_catalog(tmp_path, asset_toml("005930.KS", extra=snapshot)))


@pytest.mark.asyncio
async def test_a_group_whose_assets_are_all_unlisted_leaves_the_response(tmp_path, monkeypatch):
    body = asset_toml("005930.KS", extra='display_name = "Samsung"') + asset_toml("BTC", group="coin", listed=False)
    monkeypatch.setattr(main, "CATALOG", load_catalog(write_catalog(tmp_path, body)))

    served = await get_catalog()

    assert served["groups"] == [{"key": "kr", "label": "한국", "order": 1, "menu": "한국 주식", "title": "KR"}]
    assert [(asset["ticker"], asset["display_name"]) for asset in served["assets"]] == [("005930.KS", "Samsung")]
