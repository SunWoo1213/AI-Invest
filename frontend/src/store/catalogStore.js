import { create } from "zustand";

import { apiClient } from "../utils/apiClient";

let request = null;

const toEntry = (asset) => ({ ...asset, displayName: asset.display_name ?? asset.label });

const useCatalogStore = create((set) => ({
  status: "loading",
  groups: [],
  assets: [],
  byTicker: {},
  load: () => {
    request ??= apiClient.get("/api/market/catalog").then(
      ({ data }) => {
        const assets = data.assets.map(toEntry);
        set({
          status: "ready",
          groups: data.groups,
          assets,
          byTicker: Object.fromEntries(assets.map((asset) => [asset.ticker, asset])),
        });
      },
      (error) => {
        console.error("Failed to load asset catalog:", error);
        set({ status: "failed" });
      }
    );
    return request;
  },
}));

export default useCatalogStore;
