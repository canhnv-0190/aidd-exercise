import { createSupabaseServerClient } from "@/lib/supabase/create-supabase-server-client";
import { jsonError } from "@/lib/api/api-responses";

export type Role = "WM" | "WS" | "QA";
export type Profile = { id: string; email: string; full_name: string; role: Role };

// Every API route calls this first. proxy.ts only redirects pages; the real check happens here and in the DB.
export async function requireSignedInUser(allowedRoles?: Role[]) {
  const supabase = await createSupabaseServerClient();
  const { data, error } = await supabase.auth.getUser();
  if (error || !data.user) return { failure: jsonError("Chưa đăng nhập", 401) } as const;

  const { data: profile } = await supabase.from("profiles").select("*").eq("id", data.user.id).single<Profile>();
  if (!profile) return { failure: jsonError("Tài khoản chưa được gán vai trò", 403) } as const;
  if (allowedRoles && !allowedRoles.includes(profile.role)) {
    return { failure: jsonError(`Vai trò ${profile.role} không được làm thao tác này`, 403) } as const;
  }
  return { supabase, profile } as const;
}
