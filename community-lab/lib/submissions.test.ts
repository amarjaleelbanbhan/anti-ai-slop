import { describe, expect, it } from "vitest";
import { STATUS_TEXT, canWithdraw, snippet } from "./submissions";

describe("canWithdraw", () => {
  it.each([["open", true], ["approved", true], ["rejected", false], ["withdrawn", false], ["something_else", false]])(
    "%s -> %s", (status, expected) => expect(canWithdraw(status)).toBe(expected));

  it("every known status has text, and only the two withdrawable ones offer withdrawal", () => {
    expect(Object.keys(STATUS_TEXT).sort()).toEqual(["approved", "open", "rejected", "withdrawn"]);
    expect(Object.keys(STATUS_TEXT).filter(canWithdraw).sort()).toEqual(["approved", "open"]);
  });
});

describe("snippet", () => {
  it("collapses whitespace and leaves short text alone", () => {
    expect(snippet("  one\n\n two   three ")).toBe("one two three");
  });
  it("cuts long text to the limit with an ellipsis", () => {
    const s = snippet("word ".repeat(100), 40);
    expect(s.length).toBeLessThanOrEqual(40);
    expect(s.endsWith("…")).toBe(true);
  });
  it("does not cut text exactly at the limit", () => {
    expect(snippet("a".repeat(160))).toBe("a".repeat(160));
  });
});
