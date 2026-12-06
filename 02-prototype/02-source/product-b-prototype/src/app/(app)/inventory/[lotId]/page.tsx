"use client";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useApiData } from "@/lib/client/use-api-data";
import { Badge, Card, Loading, Message, PageTitle, STATUS_LABEL, formatDateTime } from "@/components/ui-primitives";

type LotDetail = {
  lot: Record<string, string | number | null> & { sku: { name_vi: string; name_ja: string; temperature_band: string; expiry_type: string }; supplier: { name: string } };
  events: { id: number; event_type: string; from_status: string | null; to_status: string | null; reason: string | null; created_at: string }[];
  shipments: { id: number; customer_id: string; expiry_date: string; qty: number; order_id: string | null; completed_at: string; customer: { name: string } }[];
};

const EVENT_LABEL: Record<string, string> = { received: "Nhận hàng", status_changed: "Đổi trạng thái", allocated: "Phân bổ", dispatched: "Xuất kho" };

// Traceability view for one lot: where it came from, what happened to it, which customers received it.
export default function LotDetailPage() {
  const { lotId } = useParams<{ lotId: string }>();
  const { data, error, loading } = useApiData<LotDetail>("/api/inventory/" + encodeURIComponent(lotId));
  const lot = data?.lot;

  return (
    <>
      <PageTitle title={"Lô " + lotId} subtitle="Truy xuất một bước trước / một bước sau" />
      <Link href="/inventory" className="mb-4 inline-block text-sm text-sky-700 hover:underline">← Tồn kho</Link>
      {error && <Message kind="error">{error}</Message>}
      {loading && !data && <Loading />}
      {lot && data && (
        <div className="grid gap-6 lg:grid-cols-2">
          <Card title="Thông tin lô">
            <dl className="grid grid-cols-[10rem_1fr] gap-y-1.5 text-sm">
              <dt className="text-slate-500">Sản phẩm</dt><dd>{String(lot.sku_id)} {lot.sku.name_vi} ({lot.sku.name_ja})</dd>
              <dt className="text-slate-500">Nhà cung cấp</dt><dd>{lot.supplier.name} · lô NCC {String(lot.supplier_lot)}</dd>
              <dt className="text-slate-500">Ngày SX / hạn</dt><dd>{String(lot.production_date)} → {String(lot.expiry_date)} ({lot.sku.expiry_type === "USE_BY" ? "消費期限" : "賞味期限"})</dd>
              <dt className="text-slate-500">Tồn / nhận</dt><dd>{String(lot.qty_available)} / {String(lot.qty_received)}</dd>
              <dt className="text-slate-500">Vị trí</dt><dd>{String(lot.location)}</dd>
              <dt className="text-slate-500">Trạng thái</dt><dd><Badge>{STATUS_LABEL[String(lot.status)]}</Badge></dd>
              {lot.rice_origin && (<><dt className="text-slate-500">Nguồn gốc gạo</dt><dd>{String(lot.rice_origin)}</dd></>)}
              {lot.beef_individual_id && (<><dt className="text-slate-500">Mã cá thể bò</dt><dd>{String(lot.beef_individual_id)}</dd></>)}
            </dl>
          </Card>
          <Card title="Khách đã nhận lô này">
            {data.shipments.length === 0 ? <p className="text-sm text-slate-500">Chưa giao cho khách nào.</p> : (
              <ul className="space-y-1 text-sm">
                {data.shipments.map((s) => <li key={s.id}>{formatDateTime(s.completed_at)} · {s.customer.name} · SL {s.qty}{s.order_id && " · đơn " + s.order_id}</li>)}
              </ul>
            )}
          </Card>
          <Card title="Nhật ký sự kiện" className="lg:col-span-2">
            {data.events.length === 0 ? <p className="text-sm text-slate-500">Lô nạp sẵn từ dữ liệu mẫu, chưa có sự kiện.</p> : (
              <ol className="space-y-1.5 text-sm">
                {data.events.map((e) => (
                  <li key={e.id}><span className="text-slate-500">{formatDateTime(e.created_at)}</span> · <b>{EVENT_LABEL[e.event_type] ?? e.event_type}</b>
                    {e.from_status && " " + STATUS_LABEL[e.from_status] + " →"}{e.to_status && " " + STATUS_LABEL[e.to_status]}{e.reason && " · " + e.reason}</li>
                ))}
              </ol>
            )}
          </Card>
        </div>
      )}
    </>
  );
}
