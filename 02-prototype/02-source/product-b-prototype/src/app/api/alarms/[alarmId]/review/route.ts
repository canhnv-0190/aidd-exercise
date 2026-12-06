import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError, readJsonBody } from "@/lib/api/api-responses";

// QA reviews an alarm with a note (HACCP record). The DB function refuses other roles and double reviews.
export async function POST(request: Request, ctx: RouteContext<"/api/alarms/[alarmId]/review">) {
  const auth = await requireSignedInUser(["QA"]);
  if ("failure" in auth) return auth.failure;
  const { alarmId } = await ctx.params;
  const id = Number(alarmId);
  if (!Number.isInteger(id) || id <= 0) return jsonError("Mã cảnh báo không hợp lệ", 400);
  const body = await readJsonBody<{ note?: string }>(request);
  if (!body?.note?.trim()) return jsonError("Phải ghi nhận xét khi review", 400);

  const { error } = await auth.supabase.rpc("review_alarm", { p_alarm_id: id, p_note: body.note.trim() });
  if (error) return databaseError(error);
  return NextResponse.json({ ok: true });
}
