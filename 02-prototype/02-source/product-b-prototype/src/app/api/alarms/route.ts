import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError } from "@/lib/api/api-responses";

// Alarm queue (open first, oldest due first) plus the recent logger uploads.
export async function GET() {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  const [alarms, uploads] = await Promise.all([
    auth.supabase.from("alarms")
      .select("id, device_id, band, first_at, last_at, peak_c, reading_count, status, review_due_at, reviewed_at, review_note, device:logger_devices(zone)")
      .order("status").order("review_due_at").limit(100),
    auth.supabase.from("logger_uploads").select("id, file_name, rows_total, rows_rejected, uploaded_at")
      .order("uploaded_at", { ascending: false }).limit(10),
  ]);
  const failed = [alarms, uploads].find((r) => r.error);
  if (failed?.error) return databaseError(failed.error);
  const now = Date.now();
  const withOverdue = (alarms.data ?? []).map((a) => ({ ...a, overdue: a.status === "open" && new Date(a.review_due_at).getTime() < now }));
  return NextResponse.json({ alarms: withOverdue, uploads: uploads.data });
}
