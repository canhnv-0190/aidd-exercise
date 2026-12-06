"use client";
import Link from "next/link";
import { useState } from "react";
import { useApiData } from "@/lib/client/use-api-data";
import { Card, Loading, Message, PageTitle, formatDateTime, inputClass } from "@/components/ui-primitives";

type HistoryData = {
  history: { id: number; customer_id: string; sku_id: string; lot_id: string; expiry_date: string; qty: number; order_id: string | null;
    completed_at: string; customer: { name: string }; sku: { name_vi: string } }[];
  customers: { customer_id: string; name: string }[];
};

export default function ShipmentHistoryPage() {
  const [customer, setCustomer] = useState("");
  const { data, error, loading } = useApiData<HistoryData>("/api/shipment-history" + (customer ? "?customer=" + customer : ""));
  return (
    <>
      <PageTitle title="Lịch sử giao hàng" subtitle="Hạn của lô giao gần nhất theo khách × SKU là mốc để chặn 日付逆転 ở lần phân bổ sau." />
      <select className={inputClass + " mb-4 w-72"} value={customer} onChange={(e) => setCustomer(e.target.value)} aria-label="Lọc khách hàng">
        <option value="">Mọi khách hàng</option>
        {data?.customers.map((c) => <option key={c.customer_id} value={c.customer_id}>{c.customer_id} {c.name}</option>)}
      </select>
      {error && <Message kind="error">{error}</Message>}
      {loading && !data && <Loading />}
      {data && (
        <Card>
          {data.history.length === 0 ? <p className="text-sm text-slate-500">Chưa có lần giao nào.</p> : (
            <table className="w-full text-sm">
              <thead><tr className="text-left text-slate-500"><th className="py-1">Hoàn tất</th><th>Khách</th><th>SKU</th><th>Lô</th><th>Hạn lô</th><th>SL</th><th>Đơn</th></tr></thead>
              <tbody>
                {data.history.map((h) => (
                  <tr key={h.id} className="border-t border-slate-100">
                    <td className="py-1.5">{formatDateTime(h.completed_at)}</td>
                    <td>{h.customer_id} <span className="text-slate-500">{h.customer.name}</span></td>
                    <td>{h.sku_id} <span className="text-slate-500">{h.sku.name_vi}</span></td>
                    <td><Link className="text-sky-700 hover:underline" href={"/inventory/" + h.lot_id}>{h.lot_id}</Link></td>
                    <td className="font-medium">{h.expiry_date}</td><td>{h.qty}</td><td>{h.order_id ?? "(dữ liệu mẫu)"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Card>
      )}
    </>
  );
}
