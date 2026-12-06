import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError } from "@/lib/api/api-responses";

// Stock by lot. Optional filters: ?status=available|quarantine|scrapped&band=CHILLED
export async function GET(request: Request) {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const params = new URL(request.url).searchParams;

  let query = auth.supabase
    .from("lots")
    .select("lot_id, sku_id, supplier_lot, production_date, expiry_date, qty_received, qty_available, location, status, " +
      "rice_origin, beef_individual_id, sku:skus!inner(name_vi, name_ja, temperature_band, expiry_type)")
    .order("expiry_date");
  const status = params.get("status");
  const band = params.get("band");
  if (status) query = query.eq("status", status);
  if (band) query = query.eq("sku.temperature_band", band);

  const { data, error } = await query;
  if (error) return databaseError(error);
  return NextResponse.json(data);
}
