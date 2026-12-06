// Checks the Supabase keys and database URL from .env.local. Prints OK/FAIL and masked values only.
// Run: npm run check:connection
import pg from "pg";
import { createClient } from "@supabase/supabase-js";
import { resolveDatabaseUrl } from "./resolve-database-url.mjs";

const names = ["NEXT_PUBLIC_SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY", "SUPABASE_SECRET_KEY", "SUPABASE_DB_URL", "SUPABASE_DB_PASSWORD", "DEMO_PASSWORD"];
for (const name of names) {
  const value = process.env[name] ?? "";
  let shown;
  if (!value) shown = "MISSING";
  else if (name.endsWith("PASSWORD")) shown = "đã điền (" + value.length + " ký tự)";
  else if (value.includes("[YOUR-PASSWORD]")) shown = value.replace(/:\/\/([^:]+):.*@/, "://$1:[YOUR-PASSWORD]@") + "  (mật khẩu lấy từ SUPABASE_DB_PASSWORD)";
  else if (name === "SUPABASE_DB_URL") shown = value.replace(/:\/\/([^:]+):.*@/, "://$1:***@"); // mask up to the last @
  else if (name === "NEXT_PUBLIC_SUPABASE_URL") shown = value;
  else shown = (value.startsWith("sb_") ? value.split("_").slice(0, 2).join("_") + "_" : value.slice(0, 3)) + "… (" + value.length + " ký tự)";
  console.log(name.padEnd(38), shown);
}
console.log("");

const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
try {
  const response = await fetch(url + "/auth/v1/settings", { headers: { apikey: process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY } });
  console.log("Publishable key ", response.ok ? "OK" : "FAIL HTTP " + response.status);
} catch (error) {
  console.log("Publishable key  FAIL", error.message);
}

try {
  const admin = createClient(url, process.env.SUPABASE_SECRET_KEY, { auth: { persistSession: false, autoRefreshToken: false } });
  const { error } = await admin.auth.admin.listUsers({ perPage: 1 });
  console.log("Secret key      ", error ? "FAIL " + error.message : "OK");
} catch (error) {
  console.log("Secret key       FAIL", error.message);
}

let client;
try {
  // Validate the URL shape first: a password with @ # / ? : must be percent-encoded.
  const databaseUrl = resolveDatabaseUrl();
  const parsed = new URL(databaseUrl);
  console.log("DB URL shape    ", "OK host=" + parsed.hostname + " port=" + parsed.port + " user=" + decodeURIComponent(parsed.username));
  if (parsed.port === "6543") console.log("                 ⚠ cổng 6543 là Transaction pooler — nên dùng Session pooler (5432)");
  client = new pg.Client({ connectionString: databaseUrl, ssl: { rejectUnauthorized: false }, connectionTimeoutMillis: 10000 });
  await client.connect();
  const { rows } = await client.query(
    "select current_user, split_part(version(), ' ', 2) as v, " +
      "(select count(*) from information_schema.tables where table_schema = 'public') as tables",
  );
  console.log("Database        ", "OK user=" + rows[0].current_user + " postgres=" + rows[0].v + " bảng public=" + rows[0].tables);
} catch (error) {
  const hint = error.code === "ERR_INVALID_URL"
    ? "chuỗi DB URL sai dạng: mật khẩu có ký tự @ # / ? : chưa mã hoá, hoặc thiếu phần postgresql://…@host:port/postgres"
    : error.message;
  console.log("Database         FAIL", error.code ?? "", hint);
} finally {
  await client?.end().catch(() => {});
}
