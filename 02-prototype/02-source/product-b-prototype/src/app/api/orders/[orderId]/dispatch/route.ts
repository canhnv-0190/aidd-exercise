import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError, readJsonBody } from "@/lib/api/api-responses";

type DispatchBody = { vehicle_temp?: number | string; seal_no?: string; scans?: { line_id: string; lot_id: string }[] };

// Outbound check: scanned lot must match the allocated lot, vehicle temperature must be in band, seal number required.
export async function POST(request: Request, ctx: RouteContext<"/api/orders/[orderId]/dispatch">) {
  const auth = await requireSignedInUser(["WM", "WS"]);
  if ("failure" in auth) return auth.failure;
  const { orderId } = await ctx.params;
  const body = await readJsonBody<DispatchBody>(request);
  const temp = Number(body?.vehicle_temp);
  if (body?.vehicle_temp === undefined || body.vehicle_temp === "" || !Number.isFinite(temp)) {
    return jsonError("Nhiệt độ xe phải là số", 400);
  }
  if (!body.seal_no?.trim()) return jsonError("Phải nhập số seal", 400);
  if (!Array.isArray(body.scans)) return jsonError("Chưa quét lô", 400);

  const scans = body.scans.map((s) => ({ line_id: s.line_id, lot_id: String(s.lot_id ?? "").trim() }));
  const { error } = await auth.supabase.rpc("dispatch_order", {
    p_order_id: orderId, p_vehicle_temp: temp, p_seal_no: body.seal_no.trim(), p_scans: scans,
  });
  if (error) return databaseError(error);
  return NextResponse.json({ ok: true });
}
