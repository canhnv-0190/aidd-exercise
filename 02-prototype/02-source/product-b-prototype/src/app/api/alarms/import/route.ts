import { createHash } from "node:crypto";
import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";
import { databaseError, jsonError } from "@/lib/api/api-responses";
import { groupAlarms, parseLoggerCsv, type Band } from "@/lib/domain/logger-csv-parser";

const MAX_BYTES = 2 * 1024 * 1024;

// Imports a datalogger CSV (stand-in for the real IoT feed): parse, reject bad rows, group alarms, store.
// The same file twice is refused by its SHA-256 hash, so a re-upload never doubles the alarms.
export async function POST(request: Request) {
  const auth = await requireSignedInUser(["WM", "QA"]);
  if ("failure" in auth) return auth.failure;

  let file: File | null = null;
  try {
    const form = await request.formData();
    const value = form.get("file");
    file = value instanceof File ? value : null;
  } catch {
    return jsonError("Phải gửi file CSV", 400);
  }
  if (!file || file.size === 0) return jsonError("Phải chọn file CSV", 400);
  if (file.size > MAX_BYTES) return jsonError("File quá 2 MB", 400);

  const [devices, bands] = await Promise.all([
    auth.supabase.from("logger_devices").select("device_id, band"),
    auth.supabase.from("temperature_bands").select("band, min_c, max_c"),
  ]);
  const failed = [devices, bands].find((r) => r.error);
  if (failed?.error) return databaseError(failed.error);
  const deviceBands = Object.fromEntries((devices.data ?? []).map((d) => [d.device_id, d.band]));

  const text = await file.text();
  let parsed;
  try {
    parsed = parseLoggerCsv(text, deviceBands);
  } catch (error) {
    return jsonError((error as Error).message, 400);
  }
  if (parsed.readings.length === 0) return jsonError("Không có dòng hợp lệ nào", 400);
  const bandList = (bands.data ?? []).map((b) => ({ ...b, min_c: b.min_c === null ? null : Number(b.min_c), max_c: b.max_c === null ? null : Number(b.max_c) })) as Band[];
  const alarms = groupAlarms(parsed.readings, deviceBands, bandList);

  const { data, error } = await auth.supabase.rpc("import_logger_file", {
    p_file_name: file.name, p_file_hash: createHash("sha256").update(text).digest("hex"),
    p_rows_total: parsed.rowsTotal, p_rows_rejected: parsed.rejected.length,
    p_readings: parsed.readings, p_alarms: alarms,
  });
  if (error) return databaseError(error);
  return NextResponse.json({ ...data, readings: parsed.readings.length, rejected: parsed.rejected });
}
