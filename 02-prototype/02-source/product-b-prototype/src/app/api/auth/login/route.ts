import { NextResponse } from "next/server";
import { createSupabaseServerClient } from "@/lib/supabase/create-supabase-server-client";
import { jsonError, readJsonBody } from "@/lib/api/api-responses";

export async function POST(request: Request) {
  const body = await readJsonBody<{ email?: string; password?: string }>(request);
  const email = body?.email?.trim();
  if (!email || !body?.password) return jsonError("Nhập email và mật khẩu", 400);

  const supabase = await createSupabaseServerClient();
  const { error } = await supabase.auth.signInWithPassword({ email, password: body.password });
  if (error) return jsonError("Email hoặc mật khẩu không đúng", 401);
  return NextResponse.json({ ok: true });
}
