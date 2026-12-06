"use client";
import Link from "next/link";
import { useState, type FormEvent } from "react";
import { useParams } from "next/navigation";
import type { LineEvaluation } from "@/lib/api/load-order-allocation-evaluation";
import { callApi } from "@/lib/client/call-api";
import { useApiData } from "@/lib/client/use-api-data";
import { useCurrentUser } from "@/components/current-user-context";
import { BAND_LABEL, Badge, Button, Card, Field, Loading, Message, PageTitle, STATUS_LABEL, inputClass } from "@/components/ui-primitives";

type OrderEvaluation = { order_id: string; requested_date: string; status: string; customer: { customer_id: string; name: string }; lines: LineEvaluation[] };

// Outbound check: scan each lot (typed here; a handheld scanner in the real system), record vehicle temperature and seal.
export default function OutboundCheckPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const me = useCurrentUser();
  const { data, error, loading, reload } = useApiData<OrderEvaluation>("/api/orders/" + encodeURIComponent(orderId));
  const [scans, setScans] = useState<Record<string, string>>({});
  const [vehicleTemp, setVehicleTemp] = useState("");
  const [sealNo, setSealNo] = useState("");
  const [notice, setNotice] = useState<{ kind: "error" | "success"; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const canDispatch = data?.status === "allocated" && (me?.role === "WM" || me?.role === "WS");

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setNotice(null);
    try {
      await callApi("/api/orders/" + encodeURIComponent(orderId) + "/dispatch", {
        method: "POST",
        json: { vehicle_temp: vehicleTemp, seal_no: sealNo, scans: data!.lines.map((l) => ({ line_id: l.line_id, lot_id: scans[l.line_id] ?? "" })) },
      });
      setNotice({ kind: "success", text: "Đã xuất kho. Lịch sử giao hàng đã được cập nhật — đây là mốc so sánh 日付逆転 cho lần giao sau." });
      await reload();
    } catch (e) {
      setNotice({ kind: "error", text: (e as Error).message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <PageTitle title={"Kiểm hàng xuất " + orderId} subtitle={data ? data.customer.customer_id + " " + data.customer.name + " · giao ngày " + data.requested_date : undefined} />
      <Link href="/orders" className="mb-4 inline-block text-sm text-sky-700 hover:underline">← Đơn xuất</Link>
      {error && <Message kind="error">{error}</Message>}
      {notice && <Message kind={notice.kind}>{notice.text}</Message>}
      {loading && !data && <Loading />}
      {data && data.status === "created" && <Message kind="info">Đơn chưa phân bổ. <Link className="underline" href={"/orders/" + orderId}>Phân bổ trước</Link>.</Message>}
      {data && data.status !== "created" && (
        <form onSubmit={submit}>
          <div className="mb-4 text-sm">Trạng thái: <Badge>{STATUS_LABEL[data.status]}</Badge></div>
          <Card title="Quét lô từng dòng" className="mb-6">
            <table className="w-full text-sm">
              <thead><tr className="text-left text-slate-500"><th className="py-1">Dòng</th><th>Hàng</th><th>Dải</th><th>Lô đã phân bổ</th><th>Lô quét được</th></tr></thead>
              <tbody>
                {data.lines.map((l) => {
                  const scanned = scans[l.line_id] ?? "";
                  const mismatch = scanned !== "" && scanned.trim() !== l.allocated_lot_id;
                  return (
                    <tr key={l.line_id} className="border-t border-slate-100">
                      <td className="py-2">{l.line_id}</td><td>{l.sku_id} {l.sku.name_vi} × {l.qty}</td><td>{BAND_LABEL[l.sku.temperature_band]}</td>
                      <td className="font-medium">{l.allocated_lot_id}</td>
                      <td>
                        <input className={inputClass + (mismatch ? " border-red-500" : "")} disabled={!canDispatch} placeholder="Quét / nhập mã lô"
                          value={scanned} onChange={(e) => setScans((s) => ({ ...s, [l.line_id]: e.target.value }))} aria-label={"Lô quét cho " + l.line_id} />
                        {mismatch && <span className="text-xs text-red-700">Sai lô — phải là {l.allocated_lot_id}</span>}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </Card>
          {canDispatch && (
            <Card title="Xe giao hàng">
              <div className="grid max-w-xl grid-cols-2 gap-4">
                <Field label="Nhiệt độ thùng xe (°C)" hint="Phải nằm trong dải của mọi dòng hàng" required>
                  <input className={inputClass} type="number" step="0.1" required value={vehicleTemp} onChange={(e) => setVehicleTemp(e.target.value)} />
                </Field>
                <Field label="Số seal" required><input className={inputClass} required value={sealNo} onChange={(e) => setSealNo(e.target.value)} /></Field>
              </div>
              <Button type="submit" className="mt-4" loading={busy} disabled={busy}>{busy ? "Đang ghi…" : "Xác nhận xuất kho"}</Button>
            </Card>
          )}
          {data.status === "allocated" && !canDispatch && <Message kind="info">Vai trò QA chỉ xem. Kiểm xuất do kho thực hiện.</Message>}
        </form>
      )}
    </>
  );
}
