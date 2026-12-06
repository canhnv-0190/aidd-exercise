import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError, readJsonBody } from "@/lib/api/api-responses";

type InboundCheckBody = {
  line_id: string; lot_id: string; supplier_lot: string; production_date: string; expiry_date: string;
  qty: number; measured_temp: number; package_ok: boolean; location: string; rice_origin?: string; beef_id?: string;
};

export async function GET() {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const { data, error } = await auth.supabase
    .from("inbound_checks")
    .select("id, line_id, lot_id, measured_temp_c, package_ok, decision, reason, checked_at")
    .order("checked_at", { ascending: false })
    .limit(20);
  if (error) return databaseError(error);
  return NextResponse.json(data);
}

// Records the receiving check. The DB function decides ACCEPTED / QUARANTINED / REJECTED from the measured values.
export async function POST(request: Request) {
  const auth = await requireSignedInUser(["WM", "WS"]);
  if ("failure" in auth) return auth.failure;
  const b = await readJsonBody<InboundCheckBody>(request);
  if (!b?.line_id || !b.lot_id?.trim() || !b.supplier_lot?.trim() || !b.production_date || !b.expiry_date || !b.location?.trim()) {
    return jsonError("Thiếu thông tin bắt buộc", 400);
  }
  if (!Number.isFinite(Number(b.qty)) || !Number.isFinite(Number(b.measured_temp))) {
    return jsonError("Số lượng và nhiệt độ phải là số", 400);
  }
  const { data, error } = await auth.supabase.rpc("receive_inbound", {
    p_line_id: b.line_id, p_lot_id: b.lot_id.trim(), p_supplier_lot: b.supplier_lot.trim(),
    p_production_date: b.production_date, p_expiry_date: b.expiry_date, p_qty: Number(b.qty),
    p_measured_temp: Number(b.measured_temp), p_package_ok: Boolean(b.package_ok), p_location: b.location.trim(),
    p_rice_origin: b.rice_origin ?? null, p_beef_id: b.beef_id?.trim() || null,
  });
  if (error) return databaseError(error);
  return NextResponse.json(data);
}
