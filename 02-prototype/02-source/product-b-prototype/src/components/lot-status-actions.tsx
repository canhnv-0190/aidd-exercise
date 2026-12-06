"use client";
import { useState } from "react";
import { callApi } from "@/lib/client/call-api";
import { Button, inputClass } from "@/components/ui-primitives";

const ACTIONS: Record<string, { to: string; label: string; variant: "primary" | "secondary" | "danger" }[]> = {
  available: [{ to: "quarantine", label: "Cách ly", variant: "secondary" }],
  quarantine: [{ to: "available", label: "Giải phóng", variant: "primary" }, { to: "scrapped", label: "Huỷ lô", variant: "danger" }],
  scrapped: [],
};

// QA-only quarantine / release / scrap with a mandatory reason.
export function LotStatusActions({ lotId, status, onChanged, onError }: {
  lotId: string; status: string; onChanged: () => void; onError: (message: string) => void;
}) {
  const [target, setTarget] = useState<string | null>(null);
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const actions = ACTIONS[status] ?? [];
  if (actions.length === 0) return null;

  async function confirm() {
    setBusy(true);
    try {
      await callApi("/api/inventory/" + encodeURIComponent(lotId) + "/status", { method: "POST", json: { to_status: target, reason } });
      setTarget(null);
      setReason("");
      onChanged();
    } catch (e) {
      onError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }

  if (target) {
    return (
      <div className="flex items-center gap-2">
        <input className={inputClass + " w-56"} placeholder="Lý do (bắt buộc)" value={reason} onChange={(e) => setReason(e.target.value)} autoFocus />
        <Button loading={busy} disabled={busy || !reason.trim()} onClick={confirm}>Xác nhận</Button>
        <Button variant="secondary" onClick={() => setTarget(null)}>Huỷ</Button>
      </div>
    );
  }
  return (
    <div className="flex gap-2">
      {actions.map((a) => <Button key={a.to} variant={a.variant} onClick={() => setTarget(a.to)}>{a.label}</Button>)}
    </div>
  );
}
