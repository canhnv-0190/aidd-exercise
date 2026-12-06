"use client";
import { useState } from "react";
import { useApiData } from "@/lib/client/use-api-data";
import { useCurrentUser } from "@/components/current-user-context";
import { InboundCheckForm, type InboundLine } from "@/components/inbound-check-form";
import { BAND_LABEL, Badge, Card, Loading, Message, PageTitle, formatDateTime } from "@/components/ui-primitives";

type Check = { id: number; line_id: string; lot_id: string | null; measured_temp_c: number; decision: string; reason: string | null; checked_at: string };
const DECISION_TONE = { ACCEPTED: "green", QUARANTINED: "amber", REJECTED: "red" } as const;

export default function InboundPage() {
  const me = useCurrentUser();
  const lines = useApiData<InboundLine[]>("/api/inbound/lines");
  const checks = useApiData<Check[]>("/api/inbound/checks");
  const [selected, setSelected] = useState<InboundLine | null>(null);
  const canCheck = me?.role === "WM" || me?.role === "WS";

  function done() {
    setSelected(null);
    void lines.reload();
    void checks.reload();
  }

  return (
    <>
      <PageTitle title="Kiểm hàng nhập" subtitle="Đo nhiệt độ, kiểm bao bì, ghi hạn và truy xuất nguồn gốc. Hệ thống tự quyết định nhận / cách ly / từ chối." />
      {!canCheck && <Message kind="info">Vai trò QA chỉ xem. Kiểm nhập do Quản lý kho hoặc Nhân viên kho thực hiện.</Message>}
      <div className="grid gap-6 xl:grid-cols-[1fr_1.4fr]">
        <Card title="Dòng hàng chờ kiểm">
          {lines.error && <Message kind="error">{lines.error}</Message>}
          {lines.loading && !lines.data && <Loading />}
          {lines.data?.length === 0 && <p className="text-sm text-slate-500">Đã kiểm hết.</p>}
          <ul className="divide-y divide-slate-100">
            {lines.data?.map((line) => (
              <li key={line.line_id}>
                <button disabled={!canCheck} onClick={() => setSelected(line)}
                  className={"w-full px-2 py-2.5 text-left text-sm hover:bg-slate-50 disabled:cursor-default " + (selected?.line_id === line.line_id ? "bg-sky-50" : "")}>
                  <span className="font-medium">{line.line_id}</span> · {line.sku.sku_id} {line.sku.name_vi}
                  <span className="ml-2"><Badge tone="blue">{BAND_LABEL[line.sku.temperature_band]}</Badge></span>
                  <span className="block text-xs text-slate-500">{line.appointment.supplier.name} · dự kiến {formatDateTime(line.appointment.eta)} · SL {line.expected_qty}</span>
                </button>
              </li>
            ))}
          </ul>
        </Card>
        <Card title={selected ? "Kiểm dòng " + selected.line_id : "Chọn một dòng để kiểm"}>
          {selected ? <InboundCheckForm key={selected.line_id} line={selected} onDone={done} /> : <p className="text-sm text-slate-500">Chọn dòng hàng bên trái.</p>}
        </Card>
      </div>
      <Card title="Kết quả kiểm gần đây" className="mt-6">
        {checks.error && <Message kind="error">{checks.error}</Message>}
        {checks.data?.length === 0 && <p className="text-sm text-slate-500">Chưa có lượt kiểm nào.</p>}
        {!!checks.data?.length && (
          <table className="w-full text-sm">
            <thead><tr className="text-left text-slate-500"><th className="py-1">Thời điểm</th><th>Dòng</th><th>Lô</th><th>Nhiệt đo</th><th>Kết quả</th><th>Lý do</th></tr></thead>
            <tbody>
              {checks.data.map((c) => (
                <tr key={c.id} className="border-t border-slate-100">
                  <td className="py-1.5">{formatDateTime(c.checked_at)}</td><td>{c.line_id}</td><td>{c.lot_id ?? "—"}</td>
                  <td>{c.measured_temp_c}°C</td>
                  <td><Badge tone={DECISION_TONE[c.decision as keyof typeof DECISION_TONE]}>{c.decision}</Badge></td><td>{c.reason ?? ""}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </>
  );
}
