import { describe, expect, it } from "vitest";

import { changeDirection, formatChangeBadge } from "./formatters";

describe("changeDirection", () => {
  it.each([
    [0.84, "rise"],
    [0.001, "rise"],
    ["1.5", "rise"],
    [-0.42, "fall"],
    [-0.001, "fall"],
    ["-1.5", "fall"],
  ])("%s 은 %s", (value, expected) => {
    expect(changeDirection(value)).toBe(expected);
  });

  it.each([[0], [-0], ["0"], ["0.00"]])("등락이 0(%s)이면 flat", (value) => {
    expect(changeDirection(value)).toBe("flat");
  });

  it.each([[null], [undefined], [Number.NaN], ["abc"], [""], [{}]])("값이 없거나 숫자가 아니면(%s) flat", (value) => {
    expect(changeDirection(value)).toBe("flat");
  });
});

describe("formatChangeBadge", () => {
  it.each([[0.84], [-0.42], [0], [null], [undefined]])("%s 의 방향은 changeDirection과 같다", (value) => {
    expect(formatChangeBadge(value).direction).toBe(changeDirection(value));
  });

  it("글자는 ▲, ▼, 부호 없는 0.00%", () => {
    expect(formatChangeBadge(0.84).text).toBe("▲ 0.84%");
    expect(formatChangeBadge(-0.42).text).toBe("▼ 0.42%");
    expect(formatChangeBadge(0).text).toBe("0.00%");
  });
});
