import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError } from "@/lib/api/api-responses";

// Inbound lines waiting for the receiving check, with the SKU rules the form needs (band, trace lane).
export async function GET() {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const { data, error } = await auth.supabase
    .from("inbound_lines")
    .select("line_id, expected_qty, status, appointment:inbound_appointments(appointment_id, eta, supplier:suppliers(name)), " +
      "sku:skus(sku_id, name_vi, name_ja, temperature_band, expiry_type, trace_lane, band:temperature_bands(min_c, max_c))")
    .eq("status", "PENDING")
    .order("line_id");
  if (error) return databaseError(error);
  return NextResponse.json(data);
}
