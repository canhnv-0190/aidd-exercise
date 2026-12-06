import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError } from "@/lib/api/api-responses";
import { loadOrderAllocationEvaluation } from "@/lib/api/load-order-allocation-evaluation";

// Order with, for each line, the candidate lots and why each one is allowed or blocked (日付逆転, 納品期限, 消費期限...).
export async function GET(_request: Request, ctx: RouteContext<"/api/orders/[orderId]">) {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const { orderId } = await ctx.params;
  try {
    const evaluation = await loadOrderAllocationEvaluation(auth.supabase, orderId);
    if (!evaluation) return jsonError("Không tìm thấy đơn", 404);
    return NextResponse.json(evaluation);
  } catch (error) {
    return databaseError(error as { message: string });
  }
}
