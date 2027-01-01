import { describe, expect, it } from "vitest";

import { buildFavoriteRows, buildIndexCells } from "./homeRows";

const groups = [
  { key: "macro", label: "주요 지수·환율", menu: null },
  { key: "kr_top10", label: "한국 주식 TOP10", menu: "한국 주식" },
  { key: "bonds", label: "채권 금리", menu: "채권" },
  { key: "cryptos", label: "가상자산 TOP", menu: "코인" },
];

const assets = [
  { ticker: "KTB_10Y", name: "한국 10년물 국고채", displayName: "KR 10Y", group: "bonds", home: 4 },
  { ticker: "005930.KS", name: "삼성전자", displayName: "Samsung Electronics", group: "kr_top10", home: 0 },
  { ticker: "KRW=X", name: "원/달러 환율", displayName: "USD/KRW", group: "macro", home: 3 },
  { ticker: "^KS11", name: "KOSPI", displayName: "KOSPI", group: "macro", home: 1 },
  { ticker: "^KQ11", name: "KOSDAQ", displayName: "KOSDAQ", group: "macro", home: 2 },
  { ticker: "BTC-USD", name: "비트코인", displayName: "Bitcoin", group: "cryptos", home: 0 },
];

const byTicker = Object.fromEntries(assets.map((asset) => [asset.ticker, asset]));

const prices = {
  "^KS11": { symbol: "^KS11", price: 2650.12, change_pct: 0.84 },
  "^KQ11": { symbol: "^KQ11", price: 0, change_pct: 0 },
  "KRW=X": { symbol: "KRW=X", price: 1432.5, change_pct: 0.31 },
  KTB_10Y: { symbol: "KTB_10Y", price: 3.25, change_pct: -0.42 },
  "005930.KS": { symbol: "005930.KS", price: 71200, change_pct: 0 },
  "BTC-USD": { symbol: "BTC-USD", price: 67234.1, change_pct: -1.5 },
};

describe("buildIndexCells", () => {
  const cells = buildIndexCells({ assets, prices });

  it("home 번호가 있는 자산만, 번호 순서로", () => {
    expect(cells.map((cell) => cell.ticker)).toEqual(["^KS11", "^KQ11", "KRW=X", "KTB_10Y"]);
  });

  it("이름은 카탈로그의 name, 주소는 기호를 감싼 /market/", () => {
    expect(cells[0]).toMatchObject({ name: "KOSPI", href: "/market/%5EKS11" });
    expect(cells[2].href).toBe("/market/KRW%3DX");
  });

  it("가격은 분야의 형식으로, 등락은 ▲ ▼ 와 방향으로", () => {
    expect(cells[0]).toMatchObject({ priceText: "2,650.12", change: { text: "▲ 0.84%", direction: "rise" } });
    expect(cells[3]).toMatchObject({ priceText: "3.250%", change: { text: "▼ 0.42%", direction: "fall" } });
  });

  it("price가 0이면 칸은 남고 가격과 등락이 없다", () => {
    expect(cells[1]).toEqual({ ticker: "^KQ11", name: "KOSDAQ", href: "/market/%5EKQ11", priceText: null, change: null });
  });

  it("KRW=X는 가격만 있고 등락이 없다", () => {
    expect(cells[2]).toMatchObject({ priceText: "₩1,432.50", change: null });
  });

  it("시세 응답이 없어도 칸 넷이 남는다", () => {
    const empty = buildIndexCells({ assets, prices: null });
    expect(empty).toHaveLength(4);
    expect(empty.every((cell) => cell.priceText === null && cell.change === null)).toBe(true);
  });

  it("받은 배열의 순서를 바꾸지 않는다", () => {
    const before = assets.map((asset) => asset.ticker);
    buildIndexCells({ assets, prices });
    expect(assets.map((asset) => asset.ticker)).toEqual(before);
  });
});

describe("buildFavoriteRows", () => {
  const build = (favorites, overrides = {}) =>
    buildFavoriteRows({ favorites, byTicker, groups, prices, catalogStatus: "ready", ...overrides });

  it("카탈로그에 있고 시세가 있다: 카탈로그의 이름, 분야 이름, 가격, 등락, 링크", () => {
    expect(build([{ symbol: "BTC-USD", name: "저장된 이름", categoryKey: null }])).toEqual([
      {
        symbol: "BTC-USD",
        name: "Bitcoin",
        groupName: "코인",
        href: "/detail/BTC-USD",
        retired: false,
        priceText: "$67,234.10",
        change: { text: "▼ 1.50%", direction: "fall" },
      },
    ]);
  });

  it("등락이 0이면 flat", () => {
    const [row] = build([{ symbol: "005930.KS", name: "Samsung Electronics", categoryKey: "kr_top10" }]);
    expect(row.change).toEqual({ text: "0.00%", direction: "flat" });
  });

  it("카탈로그에 있고 시세가 없다: 이름과 분야는 있고 가격과 등락이 없다. 링크", () => {
    const expected = { name: "Bitcoin", groupName: "코인", href: "/detail/BTC-USD", retired: false, priceText: null, change: null };
    const favorite = [{ symbol: "BTC-USD", name: "Bitcoin", categoryKey: "cryptos" }];
    expect(build(favorite, { prices: {} })[0]).toMatchObject(expected);
    expect(build(favorite, { prices: { "BTC-USD": { symbol: "BTC-USD", price: 0, change_pct: 0 } } })[0]).toMatchObject(expected);
    expect(build(favorite, { prices: null })[0]).toMatchObject(expected);
  });

  it("카탈로그가 ready인데 거기 없다: 저장된 이름, 제공 종료, 링크 아님", () => {
    const rows = build(
      [
        { symbol: "NVDA", name: "NVIDIA", categoryKey: "us_top10" },
        { symbol: "XAU", name: "", categoryKey: null },
      ],
      { prices: { ...prices, NVDA: { symbol: "NVDA", price: 120, change_pct: 1 } } }
    );
    expect(rows).toEqual([
      { symbol: "NVDA", name: "NVIDIA", groupName: null, href: null, retired: true, priceText: null, change: null },
      { symbol: "XAU", name: "XAU", groupName: null, href: null, retired: true, priceText: null, change: null },
    ]);
  });

  it("카탈로그가 failed다: 제공 종료라고 하지 않는다. 저장된 이름, 시세가 있으면 가격과 등락, 링크", () => {
    const rows = build(
      [
        { symbol: "BTC-USD", name: "Bitcoin", categoryKey: "cryptos" },
        { symbol: "005930.KS", name: "Samsung Electronics", categoryKey: null },
        { symbol: "NVDA", name: "NVIDIA", categoryKey: null },
      ],
      { byTicker: {}, groups: [], catalogStatus: "failed" }
    );
    expect(rows.map((row) => row.retired)).toEqual([false, false, false]);
    expect(rows[0]).toMatchObject({ name: "Bitcoin", groupName: null, href: "/detail/BTC-USD", priceText: "$67,234.10" });
    expect(rows[1]).toMatchObject({ name: "Samsung Electronics", priceText: "71,200.00", change: { direction: "flat" } });
    expect(rows[2]).toMatchObject({ name: "NVIDIA", href: "/detail/NVDA", priceText: null, change: null });
  });

  it("분야 이름은 menu, 없으면 label", () => {
    const rows = build([
      { symbol: "005930.KS", name: "x", categoryKey: null },
      { symbol: "^KS11", name: "x", categoryKey: null },
    ]);
    expect(rows.map((row) => row.groupName)).toEqual(["한국 주식", "주요 지수·환율"]);
  });

  it("가격 형식은 저장된 categoryKey가 아니라 카탈로그의 group을 따른다", () => {
    const [row] = build([{ symbol: "KTB_10Y", name: "x", categoryKey: "cryptos" }]);
    expect(row.priceText).toBe("3.250%");
  });

  it("KRW=X는 가격만 있고 등락이 없다. 주소의 기호를 감싼다", () => {
    const [row] = build([{ symbol: "KRW=X", name: "x", categoryKey: "macro" }]);
    expect(row).toMatchObject({ name: "USD/KRW", href: "/detail/KRW%3DX", priceText: "₩1,432.50", change: null });
  });

  it("저장된 순서 그대로, 관심 종목이 없으면 빈 배열", () => {
    expect(build([{ symbol: "^KS11" }, { symbol: "BTC-USD" }]).map((row) => row.symbol)).toEqual(["^KS11", "BTC-USD"]);
    expect(build([])).toEqual([]);
    expect(build(undefined)).toEqual([]);
  });
});

describe("받은 값이 어긋날 때", () => {
  const rowsFor = (info, favorites = [{ symbol: "005930.KS", name: "Samsung" }]) =>
    buildFavoriteRows({ favorites, byTicker, groups, prices: { "005930.KS": info }, catalogStatus: "ready" });

  it("가격이 숫자 글자여도 시세로 본다", () => {
    expect(rowsFor({ price: "71200", change_pct: 1 })[0].priceText).toBe("71,200.00");
  });

  it("가격이 음수면 시세 없음", () => {
    expect(rowsFor({ price: -1, change_pct: 1 })[0]).toMatchObject({ priceText: null, change: null });
  });

  it.each([undefined, null])("등락이 없으면(%s) 0.00%%를 찍지 않는다", (changePct) => {
    expect(rowsFor({ price: 71200, change_pct: changePct })[0]).toMatchObject({ priceText: "71,200.00", change: null });
  });

  it("같은 기호가 두 번 있으면 줄은 하나", () => {
    const favorites = [
      { symbol: "005930.KS", name: "Samsung" },
      { symbol: "005930.KS", name: "Samsung again" },
    ];
    expect(rowsFor({ price: 71200, change_pct: 1 }, favorites)).toHaveLength(1);
  });

  it("기호가 객체의 기본 속성 이름이어도 카탈로그에 있다고 보지 않는다", () => {
    const rows = rowsFor({ price: 1 }, [{ symbol: "constructor", name: "x" }]);
    expect(rows[0]).toMatchObject({ retired: true, href: null });
  });
});
