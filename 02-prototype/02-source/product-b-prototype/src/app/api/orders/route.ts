import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError } from "@/lib/api/api-responses";

export async function GET() {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const { data, error } = await auth.supabase
    .from("delivery_orders")
    .select("order_id, requested_date, status, customer:customers(customer_id, name), " +
      "lines:order_lines(line_id, sku_id, qty, allocated_lot_id, sku:skus(name_vi, temperature_band))")
    .order("requested_date")
    .order("order_id");
  if (error) return databaseError(error);
  return NextResponse.json(data);
}
