import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const css = readFileSync(new URL("./index.css", import.meta.url), "utf8");
const [mainCss, afterMain = ""] = css.split("@supports not");
const [fallbackCss] = afterMain.split("@layer");

const primitives = Object.fromEntries(
  [...mainCss.matchAll(/--([\w-]+):\s*(#[0-9a-fA-F]{6});/g)].map((match) => [match[1], match[2]])
);

const resolvePrimitive = (name) => {
  const value = primitives[name];
  if (!value) throw new Error(`unknown primitive --${name}`);
  return value;
};

const roles = Object.fromEntries(
  [...mainCss.matchAll(/--([\w-]+):\s*light-dark\(var\(--([\w-]+)\),\s*var\(--([\w-]+)\)\);/g)].map((match) => [
    match[1],
    { light: resolvePrimitive(match[2]), dark: resolvePrimitive(match[3]) },
  ])
);

const fallbackRoles = Object.fromEntries(
  [...fallbackCss.matchAll(/--([\w-]+):\s*var\(--([\w-]+)\);/g)].map((match) => [match[1], resolvePrimitive(match[2])])
);

const channel = (hex, index) => {
  const value = parseInt(hex.slice(1 + index * 2, 3 + index * 2), 16) / 255;
  return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
};

const luminance = (hex) => 0.2126 * channel(hex, 0) + 0.7152 * channel(hex, 1) + 0.0722 * channel(hex, 2);

const contrast = (foreground, background) => {
  const [lighter, darker] = [luminance(foreground), luminance(background)].sort((a, b) => b - a);
  return (lighter + 0.05) / (darker + 0.05);
};

const configRoles = [
  ...readFileSync(new URL("../tailwind.config.js", import.meta.url), "utf8").matchAll(/role\('([\w-]+)'\)/g),
].map((match) => match[1]);

const TEXT_MINIMUM = 4.5;
const GRAPHIC_MINIMUM = 3;

const TEXT_PAIRS = {
  text: [
    "bg",
    "surface",
    "surface-inset",
    "surface-raised",
    "surface-overlay",
    "accent-soft",
    "success-soft",
    "warning-soft",
    "danger-soft",
  ],
  "text-muted": ["bg", "surface", "surface-inset", "surface-raised", "surface-overlay"],
  "text-subtle": ["bg", "surface", "surface-inset", "surface-raised"],
  link: ["bg", "surface", "surface-inset", "warning-soft"],
  accent: ["bg", "surface", "surface-inset", "accent-soft"],
  "on-accent": ["accent", "accent-hover"],
  rise: ["bg", "surface", "surface-inset", "rise-soft"],
  fall: ["bg", "surface", "surface-inset", "fall-soft"],
  flat: ["bg", "surface", "surface-inset"],
  success: ["surface", "surface-inset", "success-soft"],
  warning: ["surface", "surface-inset", "surface-overlay", "warning-soft"],
  danger: ["surface", "surface-raised", "surface-overlay"],
};

const GRAPHIC_PAIRS = {
  "border-strong": ["bg", "surface", "surface-inset"],
  focus: ["bg", "surface", "surface-inset", "surface-raised", "surface-overlay"],
  star: ["bg", "surface", "surface-inset", "surface-raised"],
};

const cases = (pairs, minimum) =>
  Object.entries(pairs).flatMap(([foreground, backgrounds]) =>
    backgrounds.flatMap((background) =>
      ["light", "dark"].map((mode) => ({ foreground, background, mode, minimum }))
    )
  );

describe("색 역할의 대비", () => {
  it("역할을 index.css에서 읽는다", () => {
    expect(configRoles.length).toBeGreaterThanOrEqual(20);
    expect(Object.keys(roles).sort()).toEqual([...configRoles].sort());
  });

  it.each([...cases(TEXT_PAIRS, TEXT_MINIMUM), ...cases(GRAPHIC_PAIRS, GRAPHIC_MINIMUM)])(
    "$mode: $foreground / $background 은 $minimum:1 이상",
    ({ foreground, background, mode, minimum }) => {
      expect(roles[foreground], `--${foreground}`).toBeDefined();
      expect(roles[background], `--${background}`).toBeDefined();
      expect(contrast(roles[foreground][mode], roles[background][mode])).toBeGreaterThanOrEqual(minimum);
    }
  );
});

describe("light-dark()를 모르는 브라우저의 대체 값", () => {
  it.each(Object.keys(roles))("--%s 은 다크 값과 같다", (name) => {
    expect(fallbackRoles[name]).toBe(roles[name].dark);
  });
});
