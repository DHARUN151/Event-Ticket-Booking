import { describe, expect, it } from "vitest";
import { formatPrice, hasStarted, isoToLocalInput, localInputToIso } from "./utils";
import { messageFromDetail } from "./api/client";

describe("utils", () => {
  it("formats free and paid prices", () => {
    expect(formatPrice(0)).toBe("Free");
    expect(formatPrice(100)).toContain("100");
  });
  it("detects started events", () => {
    expect(hasStarted(new Date(Date.now() - 1000).toISOString())).toBe(true);
    expect(hasStarted(new Date(Date.now() + 60000).toISOString())).toBe(false);
  });
  it("round-trips datetime-local values", () => {
    const local = "2030-05-04T18:30";
    expect(isoToLocalInput(localInputToIso(local))).toBe(local);
  });
  it("extracts readable API errors", () => {
    expect(messageFromDetail("Sold out")).toBe("Sold out");
    expect(messageFromDetail([{ loc: ["body", "tickets"], msg: "must be >= 1" }])).toBe("tickets: must be >= 1");
  });
});
