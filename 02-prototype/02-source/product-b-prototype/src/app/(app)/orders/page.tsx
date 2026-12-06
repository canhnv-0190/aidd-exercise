"use client";
import Link from "next/link";
import { useApiData } from "@/lib/client/use-api-data";
import { BAND_LABEL, Badge, Card, Loading, Message, PageTitle, STATUS_LABEL } from "@/components/ui-primitives";

type Order = {
  order_id: string; requested_date: string; status: string; customer: { customer_id: string; name: string };
  lines: { line_id: string; sku_id: string; qty: number; allocated_lot_id: string | null; sku: { name_vi: string; temperature_band: string } }[];
};
const STATUS_TONE = { created: "amber", allocated: "blue", dispatched: "green" } as const;

function NextAction({ order }: { order: Order }) {
  if (order.status === "created") return <Link className="text-sky-700 hover:underline" href={"/orders/" + order.order_id}>Phân bổ lô →</Link>;
  if (order.status === "allocated") return <Link className="text-sky-700 hover:underline" href={"/outbound/" + order.order_id}>Kiểm xuất →</Link>;
  return <Link className="text-slate-600 hover:underline" href={"/orders/" + order.order_id}>Xem</Link>;
}

export default function OrdersPage() {
  const { data, error, loading } = useApiData<Order[]>("/api/orders");
  return (
    <>
      <PageTitle title="Đơn xuất" subtitle="Phân bổ lô theo FEFO, hệ thống chặn lô gây 日付逆転 hoặc vi phạm 納品期限 của từng khách." />
      {error && <Message kind="error">{error}</Message>}
      {loading && !data && <Loading />}
      {data && (
        <Card>
          <table className="w-full text-sm">
            <thead><tr className="text-left text-slate-500"><th className="py-1">Đơn</th><th>Khách</th><th>Ngày giao</th><th>Hàng</th><th>Trạng thái</th><th></th></tr></thead>
            <tbody>
              {data.map((o) => (
                <tr key={o.order_id} className="border-t border-slate-100">
                  <td className="py-2 font-medium">{o.order_id}</td>
                  <td>{o.customer.customer_id} <span className="text-slate-500">{o.customer.name}</span></td>
                  <td>{o.requested_date}</td>
                  <td>{o.lines.map((l) => (
                    <div key={l.line_id}>{l.sku_id} {l.sku.name_vi} × {l.qty} <span className="text-xs text-slate-500">({BAND_LABEL[l.sku.temperature_band]})</span>
                      {l.allocated_lot_id && <span className="text-xs text-slate-500"> → {l.allocated_lot_id}</span>}</div>
                  ))}</td>
                  <td><Badge tone={STATUS_TONE[o.status as keyof typeof STATUS_TONE]}>{STATUS_LABEL[o.status]}</Badge></td>
                  <td><NextAction order={o} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </>
  );
}
