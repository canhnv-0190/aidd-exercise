"use client";
import Link from "next/link";
import { useApiData } from "@/lib/client/use-api-data";
import { Card, Loading, Message, PageTitle } from "@/components/ui-primitives";

type Dashboard = {
  pendingInbound: number; quarantineLots: number; openAlarms: number; overdueAlarms: number;
  orders: Record<string, number>;
  expiringLots: { lot_id: string; sku_id: string; expiry_date: string; qty_available: number; location: string }[];
};

function Stat({ label, value, href, alert }: { label: string; value: number; href: string; alert?: boolean }) {
  return (
    <Link href={href} className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm hover:border-sky-400">
      <p className="text-sm text-slate-600">{label}</p>
      <p className={"mt-1 text-3xl font-semibold " + (alert && value > 0 ? "text-red-700" : "text-slate-900")}>{value}</p>
    </Link>
  );
}

export default function DashboardPage() {
  const { data, error, loading } = useApiData<Dashboard>("/api/dashboard");
  return (
    <>
      <PageTitle title="Tổng quan ca làm việc" subtitle="Số liệu đọc trực tiếp từ database (Supabase)" />
      {error && <Message kind="error">{error}</Message>}
      {loading && !data && <Loading />}
      {data && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            <Stat label="Dòng nhập chờ kiểm" value={data.pendingInbound} href="/inbound" />
            <Stat label="Đơn chờ phân bổ" value={data.orders.created} href="/orders" />
            <Stat label="Đơn chờ kiểm xuất" value={data.orders.allocated} href="/orders" />
            <Stat label="Lô đang cách ly" value={data.quarantineLots} href="/inventory?status=quarantine" alert />
            <Stat label="Cảnh báo nhiệt chưa review" value={data.openAlarms} href="/alarms" alert />
            <Stat label="Cảnh báo quá hạn 15 phút" value={data.overdueAlarms} href="/alarms" alert />
            <Stat label="Đơn đã xuất" value={data.orders.dispatched} href="/history" />
          </div>
          <Card title="Lô sắp hết hạn trong 3 ngày (ưu tiên xuất theo FEFO)">
            {data.expiringLots.length === 0 ? <p className="text-sm text-slate-500">Không có lô nào.</p> : (
              <table className="w-full text-sm">
                <thead><tr className="text-left text-slate-500"><th className="py-1">Lô</th><th>SKU</th><th>Hạn</th><th>Tồn</th><th>Vị trí</th></tr></thead>
                <tbody>
                  {data.expiringLots.map((l) => (
                    <tr key={l.lot_id} className="border-t border-slate-100">
                      <td className="py-1.5"><Link className="text-sky-700 hover:underline" href={"/inventory/" + l.lot_id}>{l.lot_id}</Link></td>
                      <td>{l.sku_id}</td><td>{l.expiry_date}</td><td>{l.qty_available}</td><td>{l.location}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </Card>
        </div>
      )}
    </>
  );
}
