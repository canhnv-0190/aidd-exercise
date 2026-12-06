"use client";
import Link from "next/link";
import { useState } from "react";
import { useParams } from "next/navigation";
import type { LineEvaluation } from "@/lib/api/load-order-allocation-evaluation";
import { callApi } from "@/lib/client/call-api";
import { useApiData } from "@/lib/client/use-api-data";
import { useCurrentUser } from "@/components/current-user-context";
import { AllocationLotTable } from "@/components/allocation-lot-table";
import { Badge, Button, Card, Loading, Message, PageTitle, STATUS_LABEL } from "@/components/ui-primitives";

type OrderEvaluation = { order_id: string; requested_date: string; status: string; customer: { customer_id: string; name: string }; lines: LineEvaluation[] };

export default function OrderAllocationPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const me = useCurrentUser();
  const { data, error, loading, reload } = useApiData<OrderEvaluation>("/api/orders/" + encodeURIComponent(orderId));
  const [picked, setPicked] = useState<Record<string, string>>({});
  const [notice, setNotice] = useState<{ kind: "error" | "success"; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  // Default per line: the lot already allocated, else the FEFO suggestion. The user's picks override it.
  const defaults = Object.fromEntries((data?.lines ?? []).flatMap((l) => {
    const lotId = l.allocated_lot_id ?? l.lots.find((x) => x.suggested)?.lot_id;
    return lotId ? [[l.line_id, lotId]] : [];
  }));
  const chosen: Record<string, string> = { ...defaults, ...picked };

  const editable = data?.status === "created" && me?.role === "WM";
  const complete = !!data && data.lines.every((l) => chosen[l.line_id]);
  const reversalCount = data?.lines.reduce((n, l) => n + l.lots.filter((x) => x.dateReversal).length, 0) ?? 0;

  async function commit() {
    setBusy(true);
    setNotice(null);
    try {
      const allocations = Object.entries(chosen).map(([line_id, lot_id]) => ({ line_id, lot_id }));
      await callApi("/api/orders/" + encodeURIComponent(orderId) + "/allocation", { method: "POST", json: { allocations } });
      setNotice({ kind: "success", text: "Đã phân bổ. Đơn chuyển sang chờ kiểm xuất." });
      setPicked({});
      await reload();
    } catch (e) {
      setNotice({ kind: "error", text: (e as Error).message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <PageTitle title={"Phân bổ đơn " + orderId} subtitle={data ? data.customer.customer_id + " " + data.customer.name + " · giao ngày " + data.requested_date : undefined} />
      <Link href="/orders" className="mb-4 inline-block text-sm text-sky-700 hover:underline">← Đơn xuất</Link>
      {error && <Message kind="error">{error}</Message>}
      {notice && <Message kind={notice.kind}>{notice.text}</Message>}
      {loading && !data && <Loading />}
      {data && (
        <>
          {reversalCount > 0 && (
            <Message kind="error">
              <b>Cảnh báo 日付逆転:</b> {reversalCount} lô có hạn sớm hơn lô đã giao trước đó cho chính khách này. Hệ thống không cho chọn các lô đó.
            </Message>
          )}
          <div className="mb-4 flex items-center gap-3 text-sm">Trạng thái: <Badge>{STATUS_LABEL[data.status]}</Badge>
            {data.status === "allocated" && <Link className="text-sky-700 hover:underline" href={"/outbound/" + orderId}>Sang kiểm xuất →</Link>}
          </div>
          <div className="space-y-6">
            {data.lines.map((line) => (
              <Card key={line.line_id} title={"Dòng " + line.line_id}>
                <AllocationLotTable line={line} chosenLotId={chosen[line.line_id]} readOnly={!editable}
                  onChoose={(lotId) => setPicked((c) => ({ ...c, [line.line_id]: lotId }))} />
              </Card>
            ))}
          </div>
          {data.status === "created" && me?.role !== "WM" && <Message kind="info">Chỉ Quản lý kho được xác nhận phân bổ.</Message>}
          {editable && (
            <div className="mt-6 flex items-center gap-3">
              <Button loading={busy} disabled={busy || !complete} onClick={commit}>{busy ? "Đang phân bổ…" : "Xác nhận phân bổ"}</Button>
              {!complete && <span className="text-sm text-red-700">Có dòng chưa có lô hợp lệ — không thể phân bổ.</span>}
            </div>
          )}
        </>
      )}
    </>
  );
}
