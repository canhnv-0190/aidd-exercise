import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError } from "@/lib/api/api-responses";

export async function GET() {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const { supabase } = auth;
  const soon = new Date(Date.now() + 3 * 86_400_000).toISOString().slice(0, 10);

  const [inbound, quarantine, expiring, orders, alarms] = await Promise.all([
    supabase.from("inbound_lines").select("line_id", { count: "exact", head: true }).eq("status", "PENDING"),
    supabase.from("lots").select("lot_id", { count: "exact", head: true }).eq("status", "quarantine"),
    supabase.from("lots").select("lot_id, sku_id, expiry_date, qty_available, location")
      .eq("status", "available").gt("qty_available", 0).lte("expiry_date", soon).order("expiry_date"),
    supabase.from("delivery_orders").select("status"),
    supabase.from("alarms").select("id, device_id, peak_c, review_due_at").eq("status", "open").order("review_due_at"),
  ]);
  const failed = [inbound, quarantine, expiring, orders, alarms].find((r) => r.error);
  if (failed?.error) return databaseError(failed.error);

  const orderCounts = { created: 0, allocated: 0, dispatched: 0 } as Record<string, number>;
  for (const o of orders.data ?? []) orderCounts[o.status] += 1;
  const now = Date.now();
  return NextResponse.json({
    pendingInbound: inbound.count ?? 0,
    quarantineLots: quarantine.count ?? 0,
    expiringLots: expiring.data ?? [],
    orders: orderCounts,
    openAlarms: alarms.data?.length ?? 0,
    overdueAlarms: (alarms.data ?? []).filter((a) => new Date(a.review_due_at).getTime() < now).length,
  });
}
