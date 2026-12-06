// Creates tables, write functions, RLS, mock data and the three demo users in a Supabase project.
// Run: npm run setup:db   (reads .env.local). Safe to re-run: the seed truncates and reloads mock data.
import { readFile, readdir } from "node:fs/promises";
import path from "node:path";
import pg from "pg";
import { createClient } from "@supabase/supabase-js";
import { resolveDatabaseUrl } from "./resolve-database-url.mjs";

const required = ["NEXT_PUBLIC_SUPABASE_URL", "SUPABASE_SECRET_KEY", "SUPABASE_DB_URL"];
const missing = required.filter((name) => !process.env[name]);
if (missing.length) {
  console.error("Thiếu biến môi trường: " + missing.join(", ") + " (xem .env.example)");
  process.exit(1);
}

// No built-in fallback: the demo password must be chosen per deployment (min 12 chars) and is never printed.
const DEMO_PASSWORD = process.env.DEMO_PASSWORD ?? "";
if (DEMO_PASSWORD.length < 12) {
  console.error("Đặt DEMO_PASSWORD (ít nhất 12 ký tự) trong file env trước khi chạy.");
  process.exit(1);
}
const DEMO_USERS = [
  { email: "wm@demo.coldchain.local", full_name: "Quản lý kho (demo)", role: "WM" },
  { email: "ws@demo.coldchain.local", full_name: "Nhân viên kho (demo)", role: "WS" },
  { email: "qa@demo.coldchain.local", full_name: "Phụ trách chất lượng (demo)", role: "QA" },
];

async function runSqlFiles(client) {
  const dir = path.join(import.meta.dirname, "..", "supabase", "sql");
  const files = (await readdir(dir)).filter((f) => f.endsWith(".sql")).sort();
  for (const file of files) {
    process.stdout.write("SQL " + file + " ... ");
    await client.query(await readFile(path.join(dir, file), "utf8"));
    console.log("ok");
  }
}

async function ensureDemoUsers(client) {
  const admin = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL, process.env.SUPABASE_SECRET_KEY, {
    auth: { autoRefreshToken: false, persistSession: false },
  });
  const { data: list, error: listError } = await admin.auth.admin.listUsers({ perPage: 1000 });
  if (listError) throw listError;

  for (const user of DEMO_USERS) {
    let authUser = list.users.find((u) => u.email === user.email);
    if (authUser) {
      const { error } = await admin.auth.admin.updateUserById(authUser.id, { password: DEMO_PASSWORD });
      if (error) throw error;
    } else {
      const { data, error } = await admin.auth.admin.createUser({ email: user.email, password: DEMO_PASSWORD, email_confirm: true });
      if (error) throw error;
      authUser = data.user;
    }
    await client.query(
      "insert into profiles (id, email, full_name, role) values ($1, $2, $3, $4) " +
        "on conflict (id) do update set email = excluded.email, full_name = excluded.full_name, role = excluded.role",
      [authUser.id, user.email, user.full_name, user.role],
    );
    console.log("User " + user.email + " (" + user.role + ") ok");
  }
}

const client = new pg.Client({ connectionString: resolveDatabaseUrl(), ssl: { rejectUnauthorized: false } });
try {
  await client.connect();
  await runSqlFiles(client);
  await ensureDemoUsers(client);
  console.log("Xong. Mật khẩu demo là giá trị DEMO_PASSWORD bạn đã đặt.");
} catch (error) {
  console.error("Lỗi:", error.message);
  process.exitCode = 1;
} finally {
  await client.end();
}
