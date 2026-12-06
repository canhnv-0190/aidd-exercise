import { NextResponse } from "next/server";

// Database functions raise "PREFIX: message". Map each prefix to an HTTP status the UI can show.
const STATUS_BY_PREFIX: Record<string, number> = { INVALID: 400, FORBIDDEN: 403, BLOCKED: 409, DUPLICATE: 409 };

export function jsonError(message: string, status: number) {
  return NextResponse.json({ error: message }, { status });
}

export function databaseError(error: { message: string }) {
  const prefix = error.message.split(":")[0];
  const status = STATUS_BY_PREFIX[prefix];
  if (status) return jsonError(error.message, status);
  console.error("database error", error.message);
  return jsonError("Lỗi hệ thống, vui lòng thử lại", 500);
}

export async function readJsonBody<T>(request: Request): Promise<T | null> {
  try {
    return (await request.json()) as T;
  } catch {
    return null;
  }
}
