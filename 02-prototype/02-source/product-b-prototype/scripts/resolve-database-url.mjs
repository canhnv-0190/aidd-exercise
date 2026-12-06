// Builds the Postgres URL for the setup scripts. SUPABASE_DB_URL may keep Supabase's "[YOUR-PASSWORD]"
// placeholder; the password then comes from SUPABASE_DB_PASSWORD and is percent-encoded here, so strong
// passwords with @ # / ? : work without manual encoding.
export function resolveDatabaseUrl(env = process.env) {
  const url = (env.SUPABASE_DB_URL ?? "").trim();
  const password = env.SUPABASE_DB_PASSWORD ?? "";
  if (!url) throw new Error("Thiếu SUPABASE_DB_URL");
  if (url.includes("[YOUR-PASSWORD]")) {
    if (!password) throw new Error("SUPABASE_DB_URL còn [YOUR-PASSWORD]: điền SUPABASE_DB_PASSWORD");
    return url.replace("[YOUR-PASSWORD]", encodeURIComponent(password));
  }
  return url;
}
