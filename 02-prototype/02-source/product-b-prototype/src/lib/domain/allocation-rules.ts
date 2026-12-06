import { fromDayNumber, toDayNumber } from "@/lib/domain/date-days";

export type WindowRule = "ONE_THIRD" | "ONE_HALF" | "LABEL_DATE_ONLY" | null;
export type LotCandidate = {
  lot_id: string; production_date: string; expiry_date: string; qty_available: number;
  status: "available" | "quarantine" | "scrapped"; location: string;
};
export type AllocationContext = {
  requestedDate: string; qty: number; expiryType: "BEST_BEFORE" | "USE_BY";
  windowRule: WindowRule; hasAgreement: boolean; lastDeliveredExpiry: string | null;
};
export type LotEvaluation = LotCandidate & {
  blocks: string[]; deliveryDeadline: string | null; dateReversal: boolean; suggested: boolean;
};

const WINDOW_FRACTION: Record<"ONE_THIRD" | "ONE_HALF", number> = { ONE_THIRD: 1 / 3, ONE_HALF: 1 / 2 };
const WINDOW_LABEL: Record<"ONE_THIRD" | "ONE_HALF", string> = { ONE_THIRD: "1/3", ONE_HALF: "1/2" };

// Last day the lot may reach the customer under the agreed rule (納品期限). null when no rule is agreed.
export function deliveryDeadline(lot: Pick<LotCandidate, "production_date" | "expiry_date">, rule: WindowRule): string | null {
  if (!rule) return null;
  if (rule === "LABEL_DATE_ONLY") return lot.expiry_date;
  const produced = toDayNumber(lot.production_date);
  const shelfLife = toDayNumber(lot.expiry_date) - produced;
  return fromDayNumber(produced + Math.floor(shelfLife * WINDOW_FRACTION[rule]));
}

// Every reason this lot cannot go to this customer on this date. Empty list = allowed.
export function lotBlocks(lot: LotCandidate, ctx: AllocationContext): { blocks: string[]; deadline: string | null; reversal: boolean } {
  const blocks: string[] = [];
  const requested = toDayNumber(ctx.requestedDate);
  const expiry = toDayNumber(lot.expiry_date);

  if (lot.status !== "available") blocks.push(`Lô đang ${lot.status === "quarantine" ? "cách ly" : "đã huỷ"}`);
  if (lot.qty_available < ctx.qty) blocks.push(`Không đủ tồn (còn ${lot.qty_available}, cần ${ctx.qty})`);
  if (ctx.expiryType === "USE_BY" && expiry <= requested) blocks.push("Đã đến 消費期限 (hạn sử dụng)");

  const reversal = ctx.lastDeliveredExpiry !== null && expiry < toDayNumber(ctx.lastDeliveredExpiry);
  if (reversal) blocks.push(`日付逆転: hạn ${lot.expiry_date} sớm hơn lô đã giao cho khách này (${ctx.lastDeliveredExpiry})`);

  const deadline = deliveryDeadline(lot, ctx.windowRule);
  if (!ctx.hasAgreement || !ctx.windowRule) {
    blocks.push("Chưa có thoả thuận 納品期限 với khách — cần xác nhận trước khi phân bổ");
  } else if (ctx.windowRule !== "LABEL_DATE_ONLY" && requested > toDayNumber(deadline!)) {
    blocks.push(`Quá 納品期限 ${WINDOW_LABEL[ctx.windowRule]} (giao muộn nhất ${deadline})`);
  } else if (ctx.windowRule === "LABEL_DATE_ONLY" && requested > expiry) {
    blocks.push("Ngày giao sau ngày hết hạn in trên nhãn");
  }
  return { blocks, deadline, reversal };
}

// FEFO: sort by expiry (then lot id), mark the first allowed lot as the suggestion.
export function evaluateLots(lots: LotCandidate[], ctx: AllocationContext): LotEvaluation[] {
  const sorted = [...lots].sort((a, b) => a.expiry_date.localeCompare(b.expiry_date) || a.lot_id.localeCompare(b.lot_id));
  let suggestionTaken = false;
  return sorted.map((lot) => {
    const { blocks, deadline, reversal } = lotBlocks(lot, ctx);
    const suggested = blocks.length === 0 && !suggestionTaken;
    if (suggested) suggestionTaken = true;
    return { ...lot, blocks, deliveryDeadline: deadline, dateReversal: reversal, suggested };
  });
}
