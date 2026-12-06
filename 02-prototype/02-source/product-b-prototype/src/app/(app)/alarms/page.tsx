"use client";
import { useState } from "react";
import { callApi } from "@/lib/client/call-api";
import { useApiData } from "@/lib/client/use-api-data";
import { useCurrentUser } from "@/components/current-user-context";
import { LoggerCsvUpload } from "@/components/logger-csv-upload";
import { BAND_LABEL, Badge, Button, Card, Loading, Message, PageTitle, formatDateTime, inputClass } from "@/components/ui-primitives";

type Alarm = {
  id: number; device_id: string; band: string; first_at: string; last_at: string; peak_c: number; reading_count: number;
  status: "open" | "reviewed"; review_due_at: string; reviewed_at: string | null; review_note: string | null; device: { zone: string }; overdue: boolean;
};
type AlarmData = { alarms: Alarm[]; uploads: { id: number; file_name: string; rows_total: number; rows_rejected: number; uploaded_at: string }[] };

export default function AlarmsPage() {
  const me = useCurrentUser();
  const { data, error, loading, reload } = useApiData<AlarmData>("/api/alarms");
  const [reviewing, setReviewing] = useState<number | null>(null);
  const [note, setNote] = useState("");
  const [notice, setNotice] = useState<{ kind: "error" | "success"; text: string } | null>(null);
  const canImport = me?.role === "WM" || me?.role === "QA";

  async function review(id: number) {
    try {
      await callApi("/api/alarms/" + id + "/review", { method: "POST", json: { note } });
      setNotice({ kind: "success", text: "Đã review cảnh báo #" + id });
      setReviewing(null);
      setNote("");
      await reload();
    } catch (e) {
      setNotice({ kind: "error", text: (e as Error).message });
    }
  }

  return (
    <>
      <PageTitle title="Cảnh báo nhiệt độ" subtitle="Các lần đo liên tiếp ngoài dải gộp thành một cảnh báo. QA phải review trong 15 phút (HACCP)." />
      {canImport && <Card title="Import CSV datalogger" className="mb-6"><LoggerCsvUpload onImported={() => void reload()} /></Card>}
      {notice && <Message kind={notice.kind}>{notice.text}</Message>}
      {error && <Message kind="error">{error}</Message>}
      {loading && !data && <Loading />}
      {data && (
        <>
          <Card title="Hàng đợi cảnh báo" className="mb-6">
            {data.alarms.length === 0 && <p className="text-sm text-slate-500">Chưa có cảnh báo. Import file mẫu &quot;vượt nhiệt khu lạnh&quot; để thử.</p>}
            {data.alarms.length > 0 && (
              <table className="w-full text-sm">
                <thead><tr className="text-left text-slate-500"><th className="py-1">#</th><th>Thiết bị</th><th>Khoảng thời gian</th><th>Đỉnh</th><th>Số lần đo</th><th>Hạn review</th><th>Trạng thái</th></tr></thead>
                <tbody>
                  {data.alarms.map((a) => {
                    const overdue = a.status === "open" && a.overdue;
                    return (
                      <tr key={a.id} className={"border-t border-slate-100 align-top " + (overdue ? "bg-red-50" : "")}>
                        <td className="py-2">{a.id}</td>
                        <td>{a.device_id} <span className="text-slate-500">{a.device.zone} · {BAND_LABEL[a.band]}</span></td>
                        <td>{formatDateTime(a.first_at)} → {formatDateTime(a.last_at)}</td>
                        <td className="font-medium text-red-700">{a.peak_c}°C</td><td>{a.reading_count}</td>
                        <td>{formatDateTime(a.review_due_at)}{overdue && <span className="block text-xs font-semibold text-red-700">Quá hạn</span>}</td>
                        <td>
                          {a.status === "reviewed" ? (<><Badge tone="green">Đã review</Badge><p className="mt-1 text-xs text-slate-600">{a.review_note}</p></>) :
                            me?.role !== "QA" ? <Badge tone="amber">Chờ QA</Badge> :
                            reviewing === a.id ? (
                              <div className="flex gap-2">
                                <input className={inputClass + " w-56"} placeholder="Nhận xét, xử lý (bắt buộc)" value={note} onChange={(e) => setNote(e.target.value)} autoFocus />
                                <Button disabled={!note.trim()} onClick={() => review(a.id)}>Lưu</Button>
                              </div>
                            ) : <Button variant="secondary" onClick={() => { setReviewing(a.id); setNote(""); }}>Review</Button>}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            )}
          </Card>
          <Card title="File đã import">
            {data.uploads.length === 0 ? <p className="text-sm text-slate-500">Chưa có file nào.</p> : (
              <ul className="space-y-1 text-sm">
                {data.uploads.map((u) => <li key={u.id}>{formatDateTime(u.uploaded_at)} · {u.file_name} · {u.rows_total} dòng ({u.rows_rejected} lỗi)</li>)}
              </ul>
            )}
          </Card>
        </>
      )}
    </>
  );
}
