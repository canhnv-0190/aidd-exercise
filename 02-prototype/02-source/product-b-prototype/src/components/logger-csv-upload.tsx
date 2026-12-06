"use client";
import { useState, type FormEvent } from "react";
import { callApi } from "@/lib/client/call-api";
import { Button, Message } from "@/components/ui-primitives";

type ImportResult = { alarms: number; readings: number; rejected: { line: number; reason: string }[] };

// Uploads a datalogger CSV. Stand-in for the live IoT feed, which is an option outside this prototype.
export function LoggerCsvUpload({ onImported }: { onImported: () => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ImportResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!file) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const body = new FormData();
      body.append("file", file);
      setResult(await callApi<ImportResult>("/api/alarms/import", { method: "POST", body }));
      onImported();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-3">
      <p className="text-sm text-slate-600">
        File mẫu: <a className="text-sky-700 underline" href="/samples/logger-chilled-excursion.csv" download>vượt nhiệt khu lạnh</a> ·{" "}
        <a className="text-sky-700 underline" href="/samples/logger-frozen-normal-with-bad-rows.csv" download>khu đông bình thường + dòng lỗi</a>
      </p>
      <input type="file" accept=".csv,text/csv" onChange={(e) => setFile(e.target.files?.[0] ?? null)} className="block text-sm" aria-label="File CSV datalogger" />
      <Button type="submit" loading={busy} disabled={busy || !file}>{busy ? "Đang import…" : "Import CSV"}</Button>
      {error && <Message kind="error">{error}</Message>}
      {result && (
        <Message kind="success">
          Đã nhận {result.readings} bản ghi, tạo {result.alarms} cảnh báo, loại {result.rejected.length} dòng lỗi.
          {result.rejected.length > 0 && (
            <ul className="mt-1 list-disc pl-5">{result.rejected.slice(0, 10).map((r) => <li key={r.line}>Dòng {r.line}: {r.reason}</li>)}</ul>
          )}
        </Message>
      )}
    </form>
  );
}
