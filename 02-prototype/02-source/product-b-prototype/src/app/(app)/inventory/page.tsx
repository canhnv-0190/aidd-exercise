"use client";
import Link from "next/link";
import { Suspense, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useApiData } from "@/lib/client/use-api-data";
import { useCurrentUser } from "@/components/current-user-context";
import { LotStatusActions } from "@/components/lot-status-actions";
import { BAND_LABEL, Badge, Card, Loading, Message, PageTitle, STATUS_LABEL, inputClass } from "@/components/ui-primitives";

type Lot = {
  lot_id: string; sku_id: string; expiry_date: string; qty_available: number; qty_received: number; location: string;
  status: string; rice_origin: string | null; beef_individual_id: string | null;
  sku: { name_vi: string; temperature_band: string; expiry_type: string };
};
const STATUS_TONE = { available: "green", quarantine: "amber", scrapped: "red" } as const;

function InventoryTable() {
  const me = useCurrentUser();
  const [status, setStatus] = useState(useSearchParams().get("status") ?? "");
  const [band, setBand] = useState("");
  const [notice, setNotice] = useState<{ kind: "error" | "success"; text: string } | null>(null);
  const query = new URLSearchParams({ ...(status && { status }), ...(band && { band }) }).toString();
  const { data, error, loading, reload } = useApiData<Lot[]>("/api/inventory" + (query ? "?" + query : ""));
  const isQa = me?.role === "QA";

  return (
    <>
      <div className="mb-4 flex gap-3">
        <select className={inputClass + " w-48"} value={status} onChange={(e) => setStatus(e.target.value)} aria-label="Lọc trạng thái">
          <option value="">Mọi trạng thái</option>
          {Object.keys(STATUS_TONE).map((s) => <option key={s} value={s}>{STATUS_LABEL[s]}</option>)}
        </select>
        <select className={inputClass + " w-48"} value={band} onChange={(e) => setBand(e.target.value)} aria-label="Lọc dải nhiệt">
          <option value="">Mọi dải nhiệt</option>
          {Object.entries(BAND_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>
      </div>
      {!isQa && <Message kind="info">Chỉ QA được cách ly / giải phóng / huỷ lô.</Message>}
      {notice && <Message kind={notice.kind}>{notice.text}</Message>}
      {error && <Message kind="error">{error}</Message>}
      {loading && !data && <Loading />}
      {data && (
        <Card>
          <table className="w-full text-sm">
            <thead><tr className="text-left text-slate-500">
              <th className="py-1">Lô</th><th>SKU</th><th>Dải</th><th>Hạn</th><th>Tồn / nhận</th><th>Vị trí</th><th>Trạng thái</th>{isQa && <th>Thao tác QA</th>}
            </tr></thead>
            <tbody>
              {data.map((l) => (
                <tr key={l.lot_id} className="border-t border-slate-100 align-middle">
                  <td className="py-2"><Link className="text-sky-700 hover:underline" href={"/inventory/" + l.lot_id}>{l.lot_id}</Link></td>
                  <td>{l.sku_id} <span className="text-slate-500">{l.sku.name_vi}</span></td>
                  <td>{BAND_LABEL[l.sku.temperature_band]}</td>
                  <td>{l.expiry_date} <span className="text-xs text-slate-500">{l.sku.expiry_type === "USE_BY" ? "消費" : "賞味"}</span></td>
                  <td>{l.qty_available} / {l.qty_received}</td><td>{l.location}</td>
                  <td><Badge tone={STATUS_TONE[l.status as keyof typeof STATUS_TONE]}>{STATUS_LABEL[l.status]}</Badge></td>
                  {isQa && <td><LotStatusActions lotId={l.lot_id} status={l.status}
                    onChanged={() => { setNotice({ kind: "success", text: "Đã cập nhật lô " + l.lot_id }); void reload(); }}
                    onError={(text) => setNotice({ kind: "error", text })} /></td>}
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </>
  );
}

export default function InventoryPage() {
  return (
    <>
      <PageTitle title="Tồn kho theo lô" subtitle="Sắp theo hạn (FEFO). Bấm mã lô để xem lịch sử truy xuất." />
      <Suspense fallback={<Loading />}><InventoryTable /></Suspense>
    </>
  );
}
