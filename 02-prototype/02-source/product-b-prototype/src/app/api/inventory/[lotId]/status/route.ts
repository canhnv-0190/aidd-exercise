import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError, readJsonBody } from "@/lib/api/api-responses";

const TARGETS = ["available", "quarantine", "scrapped"];

// Quarantine / release / scrap. QA only; the DB function also checks the role and the allowed transitions.
export async function POST(request: Request, ctx: RouteContext<"/api/inventory/[lotId]/status">) {
  const auth = await requireSignedInUser(["QA"]);
  if ("failure" in auth) return auth.failure;
  const { lotId } = await ctx.params;
  const body = await readJsonBody<{ to_status?: string; reason?: string }>(request);
  if (!body?.to_status || !TARGETS.includes(body.to_status)) return jsonError("Trạng thái đích không hợp lệ", 400);
  if (!body.reason?.trim()) return jsonError("Phải nhập lý do", 400);

  const { error } = await auth.supabase.rpc("change_lot_status", {
    p_lot_id: lotId, p_to_status: body.to_status, p_reason: body.reason.trim(),
  });
  if (error) return databaseError(error);
  return NextResponse.json({ ok: true });
}
