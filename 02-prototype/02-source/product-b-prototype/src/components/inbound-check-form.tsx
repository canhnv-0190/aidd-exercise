"use client";
import { useState, type FormEvent } from "react";
import { callApi } from "@/lib/client/call-api";
import { BAND_LABEL, Button, Field, Message, inputClass } from "@/components/ui-primitives";

export type InboundLine = {
  line_id: string; expected_qty: number;
  appointment: { appointment_id: string; eta: string; supplier: { name: string } };
  sku: { sku_id: string; name_vi: string; name_ja: string; temperature_band: string; expiry_type: string; trace_lane: string;
    band: { min_c: number | null; max_c: number | null } };
};
type Result = { decision: "ACCEPTED" | "QUARANTINED" | "REJECTED"; reason: string | null; lot_id: string };

const today = () => new Date().toISOString().slice(0, 10);
const RESULT_TEXT = { ACCEPTED: "Nhận hàng — lô vào kho, có thể xuất", QUARANTINED: "Nhận nhưng CÁCH LY — chờ QA quyết định", REJECTED: "TỪ CHỐI — không tạo lô" };

function bandText(band: { min_c: number | null; max_c: number | null }) {
  if (band.min_c === null) return "≤ " + band.max_c + "°C";
  if (band.max_c === null) return "≥ " + band.min_c + "°C";
  return band.min_c + " … " + band.max_c + "°C";
}

export function InboundCheckForm({ line, onDone }: { line: InboundLine; onDone: () => void }) {
  const [form, setForm] = useState(() => ({
    lot_id: "LOT-" + line.sku.sku_id.replace("-", "") + "-" + Date.now().toString().slice(-4),
    supplier_lot: "", production_date: today(), expiry_date: "", qty: String(line.expected_qty),
    measured_temp: "", package_ok: true, location: line.sku.temperature_band[0] + "-01-01", rice_origin: "", beef_id: "",
  }));
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<Result | null>(null);
  const [busy, setBusy] = useState(false);
  const set = (key: keyof typeof form, value: string | boolean) => setForm((f) => ({ ...f, [key]: value }));

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      setResult(await callApi<Result>("/api/inbound/checks", { method: "POST", json: { ...form, line_id: line.line_id } }));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  if (result) {
    const kind = result.decision === "ACCEPTED" ? "success" : "error";
    return (
      <div>
        <Message kind={kind}><b>{RESULT_TEXT[result.decision]}</b>{result.reason && <> — {result.reason}</>}{result.decision !== "REJECTED" && <> · Lô {result.lot_id}</>}</Message>
        <Button onClick={onDone}>Kiểm dòng tiếp theo</Button>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="space-y-4">
      <p className="text-sm text-slate-700">
        <b>{line.sku.sku_id}</b> {line.sku.name_vi} ({line.sku.name_ja}) · {line.appointment.supplier.name} ·
        dải {BAND_LABEL[line.sku.temperature_band]} <b>{bandText(line.sku.band)}</b>
      </p>
      {error && <Message kind="error">{error}</Message>}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-3">
        <Field label="Mã lô kho" required><input className={inputClass} required value={form.lot_id} onChange={(e) => set("lot_id", e.target.value)} /></Field>
        <Field label="Lô NCC" required><input className={inputClass} required value={form.supplier_lot} onChange={(e) => set("supplier_lot", e.target.value)} /></Field>
        <Field label="Số lượng" hint={"Dự kiến " + line.expected_qty} required><input className={inputClass} type="number" min="1" required value={form.qty} onChange={(e) => set("qty", e.target.value)} /></Field>
        <Field label="Ngày sản xuất" required><input className={inputClass} type="date" required value={form.production_date} onChange={(e) => set("production_date", e.target.value)} /></Field>
        <Field label={line.sku.expiry_type === "USE_BY" ? "消費期限 (hạn sử dụng)" : "賞味期限 (hạn dùng tốt nhất)"} required>
          <input className={inputClass} type="date" required value={form.expiry_date} onChange={(e) => set("expiry_date", e.target.value)} />
        </Field>
        <Field label="Nhiệt độ đo (°C)" hint="Ngoài dải → tự động cách ly" required>
          <input className={inputClass} type="number" step="0.1" required value={form.measured_temp} onChange={(e) => set("measured_temp", e.target.value)} />
        </Field>
        <Field label="Vị trí cất" required><input className={inputClass} required value={form.location} onChange={(e) => set("location", e.target.value)} /></Field>
        {line.sku.trace_lane === "rice" && (
          <Field label="Nguồn gốc gạo (bắt buộc)" required><input className={inputClass} required value={form.rice_origin} onChange={(e) => set("rice_origin", e.target.value)} placeholder="VD: Niigata, Uonuma" /></Field>
        )}
        {line.sku.trace_lane === "beef" && (
          <Field label="Mã cá thể bò (10 số)" required><input className={inputClass} required pattern="[0-9]{10}" value={form.beef_id} onChange={(e) => set("beef_id", e.target.value)} /></Field>
        )}
      </div>
      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" checked={form.package_ok} onChange={(e) => set("package_ok", e.target.checked)} />
        Bao bì nguyên vẹn (bỏ chọn nếu móp, rách, rò rỉ → từ chối nhận)
      </label>
      <Button type="submit" loading={busy} disabled={busy}>{busy ? "Đang ghi…" : "Ghi kết quả kiểm nhập"}</Button>
    </form>
  );
}
