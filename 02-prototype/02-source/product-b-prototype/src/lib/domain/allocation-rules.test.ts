import { describe, expect, it } from "vitest";
import { deliveryDeadline, evaluateLots, lotBlocks, type AllocationContext, type LotCandidate } from "./allocation-rules";

const lot = (over: Partial<LotCandidate> = {}): LotCandidate => ({
  lot_id: "L1", production_date: "2026-12-01", expiry_date: "2026-12-31", qty_available: 100,
  status: "available", location: "C-01", ...over,
});
const ctx = (over: Partial<AllocationContext> = {}): AllocationContext => ({
  requestedDate: "2026-12-06", qty: 10, expiryType: "BEST_BEFORE", windowRule: "LABEL_DATE_ONLY",
  hasAgreement: true, lastDeliveredExpiry: null, ...over,
});

describe("日付逆転 (date reversal)", () => {
  it("blocks a lot expiring one day before the last delivered lot", () => {
    const r = lotBlocks(lot({ expiry_date: "2026-12-19" }), ctx({ lastDeliveredExpiry: "2026-12-20" }));
    expect(r.reversal).toBe(true);
    expect(r.blocks.some((b) => b.startsWith("日付逆転"))).toBe(true);
  });
  it("allows the same expiry as the last delivered lot (boundary)", () => {
    expect(lotBlocks(lot({ expiry_date: "2026-12-20" }), ctx({ lastDeliveredExpiry: "2026-12-20" })).blocks).toEqual([]);
  });
  it("allows anything when the customer has no delivery history", () => {
    expect(lotBlocks(lot({ expiry_date: "2026-12-07" }), ctx()).reversal).toBe(false);
  });
});

describe("消費期限 and lot state", () => {
  it("blocks USE_BY lot expiring on the requested date", () => {
    expect(lotBlocks(lot({ expiry_date: "2026-12-06" }), ctx({ expiryType: "USE_BY" })).blocks).toContain("Đã đến 消費期限 (hạn sử dụng)");
  });
  it("allows USE_BY lot expiring the day after", () => {
    expect(lotBlocks(lot({ expiry_date: "2026-12-07" }), ctx({ expiryType: "USE_BY" })).blocks).toEqual([]);
  });
  it("blocks quarantined lots and short stock", () => {
    expect(lotBlocks(lot({ status: "quarantine", qty_available: 9 }), ctx()).blocks).toHaveLength(2);
  });
  it("allows exactly enough stock", () => {
    expect(lotBlocks(lot({ qty_available: 10 }), ctx()).blocks).toEqual([]);
  });
});

describe("納品期限 window rules", () => {
  it("computes 1/3 and 1/2 deadlines from shelf life", () => {
    const l = { production_date: "2026-12-01", expiry_date: "2026-12-31" }; // 30 days
    expect(deliveryDeadline(l, "ONE_THIRD")).toBe("2026-12-11");
    expect(deliveryDeadline(l, "ONE_HALF")).toBe("2026-12-16");
    expect(deliveryDeadline(l, "LABEL_DATE_ONLY")).toBe("2026-12-31");
    expect(deliveryDeadline(l, null)).toBeNull();
  });
  it("allows delivery on the deadline and blocks the day after", () => {
    expect(lotBlocks(lot(), ctx({ windowRule: "ONE_THIRD", requestedDate: "2026-12-11" })).blocks).toEqual([]);
    expect(lotBlocks(lot(), ctx({ windowRule: "ONE_THIRD", requestedDate: "2026-12-12" })).blocks[0]).toMatch(/納品期限 1\/3/);
  });
  it("blocks a label-date lot delivered after its expiry", () => {
    expect(lotBlocks(lot({ expiry_date: "2026-12-05" }), ctx()).blocks[0]).toMatch(/sau ngày hết hạn/);
  });
  it("blocks when no window rule is agreed with the customer", () => {
    expect(lotBlocks(lot(), ctx({ windowRule: null })).blocks[0]).toMatch(/Chưa có thoả thuận/);
    expect(lotBlocks(lot(), ctx({ hasAgreement: false })).blocks[0]).toMatch(/Chưa có thoả thuận/);
  });
});

describe("FEFO suggestion", () => {
  it("suggests the earliest-expiring allowed lot, skipping blocked ones", () => {
    const result = evaluateLots(
      [lot({ lot_id: "LATE", expiry_date: "2026-12-30" }), lot({ lot_id: "REV", expiry_date: "2026-12-13" }),
       lot({ lot_id: "OK", expiry_date: "2026-12-20" })],
      ctx({ lastDeliveredExpiry: "2026-12-15" }),
    );
    expect(result.map((r) => r.lot_id)).toEqual(["REV", "OK", "LATE"]);
    expect(result.filter((r) => r.suggested).map((r) => r.lot_id)).toEqual(["OK"]);
  });
  it("suggests nothing when every lot is blocked", () => {
    expect(evaluateLots([lot({ status: "scrapped" })], ctx()).some((r) => r.suggested)).toBe(false);
  });
});
