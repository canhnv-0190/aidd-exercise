import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError } from "@/lib/api/api-responses";

// Delivery history per customer x SKU: the baseline the 日付逆転 check compares against. Optional ?customer=CUS-003
export async function GET(request: Request) {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const customer = new URL(request.url).searchParams.get("customer");

  let query = auth.supabase
    .from("shipment_history")
    .select("id, customer_id, sku_id, lot_id, expiry_date, qty, order_id, completed_at, customer:customers(name), sku:skus(name_vi)")
    .order("completed_at", { ascending: false })
    .limit(200);
  if (customer) query = query.eq("customer_id", customer);
  const [history, customers] = await Promise.all([query, auth.supabase.from("customers").select("customer_id, name").order("customer_id")]);
  const failed = [history, customers].find((r) => r.error);
  if (failed?.error) return databaseError(failed.error);
  return NextResponse.json({ history: history.data, customers: customers.data });
}
