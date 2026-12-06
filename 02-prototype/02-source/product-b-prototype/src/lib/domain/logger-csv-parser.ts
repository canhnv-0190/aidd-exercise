export type Band = { band: string; min_c: number | null; max_c: number | null };
export type Reading = { device_id: string; recorded_at: string; value_c: number };
export type RejectedRow = { line: number; reason: string };
export type AlarmDraft = {
  device_id: string; band: string; first_at: string; last_at: string; peak_c: number; reading_count: number;
};

const HEADER = ["device_id", "recorded_at", "value_c"];

export function isInBand(band: Band, value: number): boolean {
  return (band.min_c === null || value >= band.min_c) && (band.max_c === null || value <= band.max_c);
}

// Parses a datalogger CSV (device_id,recorded_at,value_c). Bad rows are rejected with a reason, never dropped silently.
export function parseLoggerCsv(text: string, deviceBands: Record<string, string>) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/);
  const header = lines[0]?.split(",").map((h) => h.trim().toLowerCase());
  if (!header || HEADER.some((h, i) => header[i] !== h)) {
    throw new Error("INVALID: dòng tiêu đề phải là " + HEADER.join(","));
  }
  const readings: Reading[] = [];
  const rejected: RejectedRow[] = [];
  lines.slice(1).forEach((raw, index) => {
    const line = index + 2;
    if (raw.trim() === "") return;
    const [device, time, value] = raw.split(",").map((c) => c.trim());
    const at = new Date(time ?? "");
    const num = Number(value);
    if (!device || !(device in deviceBands)) rejected.push({ line, reason: "Thiết bị không đăng ký: " + (device || "(trống)") });
    else if (!time || Number.isNaN(at.getTime())) rejected.push({ line, reason: "Thời điểm không hợp lệ: " + (time ?? "") });
    else if (value === undefined || value === "" || !Number.isFinite(num)) rejected.push({ line, reason: "Nhiệt độ không phải số: " + (value ?? "") });
    else readings.push({ device_id: device, recorded_at: at.toISOString(), value_c: num });
  });
  return { readings, rejected, rowsTotal: readings.length + rejected.length };
}

// Consecutive out-of-band readings of one device become one alarm (not one alarm per reading).
export function groupAlarms(readings: Reading[], deviceBands: Record<string, string>, bands: Band[]): AlarmDraft[] {
  const bandByName = new Map(bands.map((b) => [b.band, b]));
  const byDevice = new Map<string, Reading[]>();
  for (const r of readings) byDevice.set(r.device_id, [...(byDevice.get(r.device_id) ?? []), r]);

  const alarms: AlarmDraft[] = [];
  for (const [device, list] of byDevice) {
    const band = bandByName.get(deviceBands[device])!;
    let current: AlarmDraft | null = null;
    for (const r of [...list].sort((a, b) => a.recorded_at.localeCompare(b.recorded_at))) {
      if (isInBand(band, r.value_c)) { current = null; continue; }
      if (!current) {
        current = { device_id: device, band: band.band, first_at: r.recorded_at, last_at: r.recorded_at, peak_c: r.value_c, reading_count: 0 };
        alarms.push(current);
      }
      current.last_at = r.recorded_at;
      current.reading_count += 1;
      if (distanceFromBand(band, r.value_c) > distanceFromBand(band, current.peak_c)) current.peak_c = r.value_c;
    }
  }
  return alarms;
}

function distanceFromBand(band: Band, value: number): number {
  if (band.max_c !== null && value > band.max_c) return value - band.max_c;
  if (band.min_c !== null && value < band.min_c) return band.min_c - value;
  return 0;
}
