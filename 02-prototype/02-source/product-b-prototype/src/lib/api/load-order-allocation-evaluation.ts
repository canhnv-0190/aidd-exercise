import type { SupabaseClient } from "@supabase/supabase-js";
import { evaluateLots, type LotCandidate, type LotEvaluation, type WindowRule } from "@/lib/domain/allocation-rules";

type OrderLineRow = {
  line_id: string; sku_id: string; qty: number; allocated_lot_id: string | null;
  sku: { name_vi: string; name_ja: string; temperature_band: string; expiry_type: "BEST_BEFORE" | "USE_BY" };
};
type OrderRow = {
  order_id: string; requested_date: string; status: string;
  customer: { customer_id: string; name: string }; lines: OrderLineRow[];
};
export type LineEvaluation = OrderLineRow & {
  windowRule: WindowRule; hasAgreement: boolean; lastDeliveredExpiry: string | null; lots: LotEvaluation[];
};

// Loads an order and, for each line, every candidate lot with the reasons it may or may not be shipped (FEFO order).
export async function loadOrderAllocationEvaluation(supabase: SupabaseClient, orderId: string) {
  const { data: order, error } = await supabase
    .from("delivery_orders")
    .select("order_id, requested_date, status, customer:customers(customer_id, name), " +
      "lines:order_lines(line_id, sku_id, qty, allocated_lot_id, sku:skus(name_vi, name_ja, temperature_band, expiry_type))")
    .eq("order_id", orderId)
    .maybeSingle<OrderRow>();
  if (error) throw error;
  if (!order) return null;

  const customerId = order.customer.customer_id;
  const lines: LineEvaluation[] = await Promise.all(order.lines.map(async (line) => {
    const [agreement, last, lots] = await Promise.all([
      supabase.from("customer_sku_agreements").select("window_rule").eq("customer_id", customerId).eq("sku_id", line.sku_id).maybeSingle(),
      supabase.from("shipment_history").select("expiry_date").eq("customer_id", customerId).eq("sku_id", line.sku_id)
        .order("completed_at", { ascending: false }).order("id", { ascending: false }).limit(1).maybeSingle(),
      supabase.from("lots").select("lot_id, production_date, expiry_date, qty_available, status, location")
        .eq("sku_id", line.sku_id).neq("status", "scrapped").gt("qty_available", 0),
    ]);
    const failed = [agreement, last, lots].find((r) => r.error);
    if (failed?.error) throw failed.error;

    const windowRule = (agreement.data?.window_rule ?? null) as WindowRule;
    const lastDeliveredExpiry = (last.data?.expiry_date as string | undefined) ?? null;
    const evaluated = evaluateLots((lots.data ?? []) as LotCandidate[], {
      requestedDate: order.requested_date, qty: Number(line.qty), expiryType: line.sku.expiry_type,
      windowRule, hasAgreement: Boolean(agreement.data), lastDeliveredExpiry,
    });
    return { ...line, windowRule, hasAgreement: Boolean(agreement.data), lastDeliveredExpiry, lots: evaluated };
  }));

  return { order_id: order.order_id, requested_date: order.requested_date, status: order.status, customer: order.customer, lines };
}
