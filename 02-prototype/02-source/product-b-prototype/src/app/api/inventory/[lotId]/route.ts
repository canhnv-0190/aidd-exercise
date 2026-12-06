import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError } from "@/lib/api/api-responses";

// One lot with its full event trail (traceability: received → status changes → allocated → dispatched).
export async function GET(_request: Request, ctx: RouteContext<"/api/inventory/[lotId]">) {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const { lotId } = await ctx.params;

  const [lot, events, shipments] = await Promise.all([
    auth.supabase.from("lots").select("*, sku:skus(*), supplier:suppliers(name)").eq("lot_id", lotId).maybeSingle(),
    auth.supabase.from("lot_events").select("*").eq("lot_id", lotId).order("created_at"),
    auth.supabase.from("shipment_history").select("*, customer:customers(name)").eq("lot_id", lotId).order("completed_at"),
  ]);
  const failed = [lot, events, shipments].find((r) => r.error);
  if (failed?.error) return databaseError(failed.error);
  if (!lot.data) return jsonError("Không tìm thấy lô", 404);
  return NextResponse.json({ lot: lot.data, events: events.data, shipments: shipments.data });
}
