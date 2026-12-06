"use client";
import type { LineEvaluation } from "@/lib/api/load-order-allocation-evaluation";
import { Badge, STATUS_LABEL } from "@/components/ui-primitives";

const RULE_LABEL: Record<string, string> = { ONE_THIRD: "1/3", ONE_HALF: "1/2", LABEL_DATE_ONLY: "theo ngày in nhãn" };

// Candidate lots for one order line, FEFO order, with every blocking reason shown next to the lot.
export function AllocationLotTable({ line, chosenLotId, onChoose, readOnly }: {
  line: LineEvaluation; chosenLotId: string | undefined; onChoose: (lotId: string) => void; readOnly: boolean;
}) {
  return (
    <div>
      <div className="mb-2 flex flex-wrap gap-x-6 gap-y-1 text-sm text-slate-700">
        <span><b>{line.sku_id}</b> {line.sku.name_vi} × {line.qty}</span>
        <span>納品期限: <b>{line.windowRule ? RULE_LABEL[line.windowRule] : "chưa thoả thuận"}</b></span>
        <span>Hạn lô giao gần nhất cho khách này: <b>{line.lastDeliveredExpiry ?? "chưa giao lần nào"}</b></span>
      </div>
      <table className="w-full text-sm">
        <thead><tr className="text-left text-slate-500"><th className="w-8"></th><th className="py-1">Lô</th><th>Hạn</th><th>Giao muộn nhất</th><th>Tồn</th><th>Vị trí</th><th>Đánh giá</th></tr></thead>
        <tbody>
          {line.lots.length === 0 && <tr><td colSpan={7} className="py-2 text-slate-500">Không có lô nào còn tồn.</td></tr>}
          {line.lots.map((lot) => {
            const blocked = lot.blocks.length > 0;
            return (
              <tr key={lot.lot_id} className={"border-t border-slate-100 align-top " + (lot.dateReversal ? "bg-red-50" : "")}>
                <td className="py-2">
                  <input type="radio" name={line.line_id} aria-label={"Chọn " + lot.lot_id} disabled={readOnly || blocked}
                    checked={chosenLotId === lot.lot_id} onChange={() => onChoose(lot.lot_id)} />
                </td>
                <td className="py-2 font-medium">{lot.lot_id}{lot.suggested && <span className="ml-2"><Badge tone="green">FEFO đề xuất</Badge></span>}</td>
                <td>{lot.expiry_date}</td><td>{lot.deliveryDeadline ?? "—"}</td><td>{lot.qty_available}</td><td>{lot.location}</td>
                <td>
                  {!blocked && <Badge tone="green">Được phép giao</Badge>}
                  {lot.status !== "available" && <Badge tone="amber">{STATUS_LABEL[lot.status]}</Badge>}
                  <ul className="mt-1 space-y-0.5">
                    {lot.blocks.map((b) => <li key={b} className={b.startsWith("日付逆転") ? "font-semibold text-red-700" : "text-red-700"}>⛔ {b}</li>)}
                  </ul>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
