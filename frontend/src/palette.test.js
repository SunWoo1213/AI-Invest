import { readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

const SRC = fileURLToPath(new URL(".", import.meta.url));

const NOT_MIGRATED = ["pages/NotificationsSettings.jsx", "components/ProtectedRoute.jsx"];

const PALETTE =
  /\b(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-(?:50|[1-9]00|950)\b/;
const BLACK_WHITE =
  /\b(?:bg|text|border|ring|from|to|via|fill|stroke|shadow|placeholder|divide|outline|decoration)-(?:black|white)\b/;
const HEX = /#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b/;

const sourceFiles = (dir) =>
  readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(path);
    return /\.(js|jsx)$/.test(entry.name) && !/\.test\.js$/.test(entry.name) ? [path] : [];
  });

const files = sourceFiles(SRC)
  .map((path) => relative(SRC, path).replaceAll("\\", "/"))
  .filter((path) => !NOT_MIGRATED.includes(path));

describe("화면 코드는 색을 역할 이름으로만 쓴다", () => {
  it("검사할 파일을 찾는다", () => {
    expect(files.length).toBeGreaterThan(20);
  });

  it.each(files)("%s", (path) => {
    const offending = readFileSync(join(SRC, path), "utf8")
      .split("\n")
      .map((line, index) => ({ line: index + 1, text: line.trim() }))
      .filter(({ text }) => PALETTE.test(text) || BLACK_WHITE.test(text) || HEX.test(text));
    expect(offending).toEqual([]);
  });
});
