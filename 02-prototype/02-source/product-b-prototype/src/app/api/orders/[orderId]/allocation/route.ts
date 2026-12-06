import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError, readJsonBody } from "@/lib/api/api-responses";
import { loadOrderAllocationEvaluation } from "@/lib/api/load-order-allocation-evaluation";

type Allocation = { line_id: string; lot_id: string };

// Commits the chosen lot per line. Rules are evaluated again here (all of them) and again in the DB
// (status, stock, 消費期限, 日付逆転, 納品期限, under a row lock), so a stale screen or a crafted request cannot ship a blocked lot.
export async function POST(request: Request, ctx: RouteContext<"/api/orders/[orderId]/allocation">) {
  const auth = await requireSignedInUser(["WM"]);
  if ("failure" in auth) return auth.failure;
  const { orderId } = await ctx.params;
  const body = await readJsonBody<{ allocations?: Allocation[] }>(request);
  const allocations = body?.allocations;
  if (!Array.isArray(allocations) || allocations.length === 0) return jsonError("Chưa chọn lô", 400);

  try {
    const evaluation = await loadOrderAllocationEvaluation(auth.supabase, orderId);
    if (!evaluation) return jsonError("Không tìm thấy đơn", 404);
    if (evaluation.status !== "created") return jsonError("Đơn đã được phân bổ", 409);
    if (new Set(allocations.map((a) => a.line_id)).size !== evaluation.lines.length) {
      return jsonError("Phải chọn đúng một lô cho mỗi dòng đơn", 400);
    }
    for (const a of allocations) {
      const line = evaluation.lines.find((l) => l.line_id === a.line_id);
      const lot = line?.lots.find((l) => l.lot_id === a.lot_id);
      if (!line || !lot) return jsonError("Lô " + a.lot_id + " không phải lô hợp lệ cho dòng " + a.line_id, 400);
      if (lot.blocks.length > 0) return jsonError("BLOCKED: " + lot.lot_id + " — " + lot.blocks.join("; "), 409);
    }
  } catch (error) {
    return databaseError(error as { message: string });
  }

  const { error } = await auth.supabase.rpc("allocate_order", { p_order_id: orderId, p_allocations: allocations });
  if (error) return databaseError(error);
  return NextResponse.json({ ok: true });
}
