import { describe, expect, it } from "vitest";
import { groupAlarms, parseLoggerCsv, type Band } from "./logger-csv-parser";

const devices = { "DL-C01": "CHILLED", "DL-F01": "FROZEN" };
const bands: Band[] = [{ band: "CHILLED", min_c: 0, max_c: 5 }, { band: "FROZEN", min_c: null, max_c: -18 }];
const csv = (rows: string[]) => ["device_id,recorded_at,value_c", ...rows].join("\n");
const read = (device: string, minute: number, value: number) => ({
  device_id: device, recorded_at: "2026-12-05T01:" + String(minute).padStart(2, "0") + ":00.000Z", value_c: value,
});

describe("parseLoggerCsv", () => {
  it("rejects a wrong header", () => {
    expect(() => parseLoggerCsv("a,b,c\n", devices)).toThrow(/INVALID/);
  });
  it("keeps valid rows and rejects bad ones with line numbers", () => {
    const r = parseLoggerCsv(csv([
      "DL-C01,2026-12-05T01:00:00+09:00,3.1", "DL-X99,2026-12-05T01:00:00+09:00,3", "DL-C01,not-a-date,3",
      "DL-C01,2026-12-05T01:05:00+09:00,abc", "DL-C01,2026-12-05T01:10:00+09:00,", "",
    ]), devices);
    expect(r.readings).toHaveLength(1);
    expect(r.rejected.map((x) => x.line)).toEqual([3, 4, 5, 6]);
    expect(r.rowsTotal).toBe(5);
  });
  it("accepts a BOM and CRLF line endings", () => {
    const text = "﻿" + csv(["DL-C01,2026-12-05T01:00:00Z,2"]).replace(/\n/g, "\r\n");
    expect(parseLoggerCsv(text, devices).readings).toHaveLength(1);
  });
});

describe("groupAlarms", () => {
  it("merges consecutive out-of-band readings and keeps the worst value", () => {
    const alarms = groupAlarms([read("DL-C01", 0, 4), read("DL-C01", 5, 6.2), read("DL-C01", 10, 8.4), read("DL-C01", 15, 7)], devices, bands);
    expect(alarms).toEqual([{ device_id: "DL-C01", band: "CHILLED", first_at: "2026-12-05T01:05:00.000Z",
      last_at: "2026-12-05T01:15:00.000Z", peak_c: 8.4, reading_count: 3 }]);
  });
  it("starts a new alarm after the temperature returns to band", () => {
    expect(groupAlarms([read("DL-C01", 0, 6), read("DL-C01", 5, 3), read("DL-C01", 10, -1)], devices, bands)).toHaveLength(2);
  });
  it("treats band edges as in band and handles the open-ended frozen band", () => {
    expect(groupAlarms([read("DL-C01", 0, 0), read("DL-C01", 5, 5), read("DL-F01", 0, -18), read("DL-F01", 5, -30)], devices, bands)).toEqual([]);
    expect(groupAlarms([read("DL-F01", 0, -17.5)], devices, bands)[0].peak_c).toBe(-17.5);
  });
  it("sorts readings by time before grouping", () => {
    expect(groupAlarms([read("DL-C01", 10, 7), read("DL-C01", 5, 3), read("DL-C01", 0, 7)], devices, bands)).toHaveLength(2);
  });
});
