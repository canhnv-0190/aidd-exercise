// Runs the prototype SQL on PGlite with a stubbed Supabase auth schema and checks the key business rules.
import { PGlite } from "@electric-sql/pglite";
import { readFileSync, readdirSync } from "node:fs";
import path from "node:path";

const sqlDir = process.argv[2] ?? path.join(import.meta.dirname, "..", "supabase", "sql");
const db = new PGlite();
const results = [];
const check = (name, ok, detail = "") => { results.push({ name, ok }); console.log((ok ? "PASS " : "FAIL ") + name + (detail ? " — " + detail : "")); };

await db.exec(`
  create role anon; create role authenticated;
  create schema auth;
  create table auth.users (id uuid primary key);
  create function auth.uid() returns uuid language sql stable as $$ select nullif(current_setting('app.uid', true), '')::uuid $$;
  grant usage on schema public, auth to anon, authenticated;
  grant execute on function auth.uid() to anon, authenticated;
  -- Same broad defaults Supabase gives anon/authenticated, so RLS and revokes are tested for real.
  alter default privileges in schema public grant all on tables to anon, authenticated;
  alter default privileges in schema public grant all on sequences to anon, authenticated;
  alter default privileges in schema public grant execute on functions to anon, authenticated;
`);
for (const f of readdirSync(sqlDir).filter((f) => f.endsWith(".sql")).sort()) {
  await db.exec(readFileSync(path.join(sqlDir, f), "utf8"));
  console.log("loaded " + f);
}
const users = { WM: "00000000-0000-0000-0000-000000000001", WS: "00000000-0000-0000-0000-000000000002", QA: "00000000-0000-0000-0000-000000000003" };
for (const [role, id] of Object.entries(users)) {
  await db.query("insert into auth.users values ($1)", [id]);
  await db.query("insert into profiles values ($1, $2, $3, $4)", [id, role.toLowerCase() + "@demo", role, role]);
}
const as = (role) => db.exec(`select set_config('app.uid', '${role ? users[role] : ""}', false)`);
async function expectError(name, sql, params, pattern) {
  try { await db.query(sql, params); check(name, false, "no error"); }
  catch (e) { check(name, pattern.test(e.message), e.message); }
}

// Allocation: 日付逆転
await as("WM");
await expectError("CUS-003 blocked from CHI002-A (日付逆転)", "select allocate_order('ORD-1001', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-A" }])], /^BLOCKED: 日付逆転/);
await db.query("select allocate_order('ORD-1001', $1::jsonb)", [JSON.stringify([{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }])]);
const alloc = await db.query("select status, (select qty_available from lots where lot_id='LOT-CHI002-B') q from delivery_orders where order_id='ORD-1001'");
check("CHI002-B allocates, stock 60→40", alloc.rows[0].status === "allocated" && Number(alloc.rows[0].q) === 40);
await expectError("FRO002-B blocked for CUS-002 (日付逆転)", "select allocate_order('ORD-1003', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1003-1", lot_id: "LOT-FRO002-B" }])], /日付逆転/);
await expectError("quarantine lot cannot be allocated", "select allocate_order('ORD-1003', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1003-1", lot_id: "LOT-CHI003-Q" }])], /^INVALID|^BLOCKED/);
await as("WS");
await expectError("WS cannot allocate", "select allocate_order('ORD-1002', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1002-1", lot_id: "LOT-AMB001-A" }])], /^FORBIDDEN/);

// Dispatch
await expectError("dispatch refuses wrong scanned lot", "select dispatch_order('ORD-1001', 3, 'S-1', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-A" }])], /^BLOCKED: dòng/);
await expectError("dispatch refuses warm truck", "select dispatch_order('ORD-1001', 8, 'S-1', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }])], /nhiệt xe/);
await db.query("select dispatch_order('ORD-1001', 3, 'S-1', $1::jsonb)", [JSON.stringify([{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }])]);
const last = await db.query("select app_last_delivered_expiry('CUS-003','CHI-002') d, current_date + 20 e");
check("dispatch updates 日付逆転 baseline to +20", String(last.rows[0].d) === String(last.rows[0].e));

// Inbound
const recv = (temp, ok = true, line = "IL-01-1", lot = "LOT-T1") => db.query(
  "select receive_inbound($1, $2, 'S', current_date, current_date + 5, 10, $3, $4, 'C-09-09') r", [line, lot, temp, ok]);
check("in-band inbound accepted", (await recv(3)).rows[0].r.decision === "ACCEPTED");
check("warm inbound quarantined", (await recv(9, true, "IL-01-2", "LOT-T2")).rows[0].r.decision === "QUARANTINED");
await expectError("beef needs 10-digit id", "select receive_inbound('IL-02-1','LOT-T3','S',current_date,current_date+3,5,2,true,'C-1',null,'123')", [], /BR-TRACE-02/);
await expectError("line cannot be checked twice", "select receive_inbound('IL-01-1','LOT-T4','S',current_date,current_date+3,5,2,true,'C-1')", [], /^INVALID/);
check("damaged package rejected, no lot", (await recv(2, false, "IL-04-1", "LOT-T5")).rows[0].r.decision === "REJECTED" &&
  (await db.query("select count(*)::int n from lots where lot_id='LOT-T5'")).rows[0].n === 0);

// QA status + alarms
await expectError("WS cannot release quarantine", "select change_lot_status('LOT-T2','available','ok')", [], /^FORBIDDEN/);
await as("QA");
await db.query("select change_lot_status('LOT-T2','available','re-measured 3.5C')");
check("QA releases quarantined lot", (await db.query("select status from lots where lot_id='LOT-T2'")).rows[0].status === "available");
await expectError("scrapped transition rule", "select change_lot_status('LOT-T2','scrapped','x')", [], /^INVALID/);
const imp = (hash) => db.query("select import_logger_file('f.csv', $1, 3, 0, $2::jsonb, $3::jsonb) r", [hash,
  JSON.stringify([{ device_id: "DL-C01", recorded_at: "2026-12-05T00:00:00Z", value_c: 7 }]),
  JSON.stringify([{ device_id: "DL-C01", band: "CHILLED", first_at: "2026-12-05T00:00:00Z", last_at: "2026-12-05T00:00:00Z", peak_c: 7, reading_count: 1 }])]);
check("logger import creates alarm", (await imp("h1")).rows[0].r.alarms === 1);
await expectError("same file twice refused", "select import_logger_file('f.csv','h1',1,0,'[]','[]')", [], /^DUPLICATE/);
await db.query("select review_alarm(1, 'door left open, closed')");
await expectError("alarm cannot be reviewed twice", "select review_alarm(1, 'again')", [], /^INVALID/);
await as(null);
await expectError("anonymous caller refused", "select review_alarm(1, 'x')", [], /^FORBIDDEN/);

// Review fixes (2026-12-05)
const countAs = async (dbRole, uid, table) => {
  await db.exec(`select set_config('app.uid', '${uid}', false); set role ${dbRole}`);
  try { return (await db.query(`select count(*)::int n from ${table}`)).rows[0].n; }
  catch (e) { return "error: " + e.message; }
  finally { await db.exec("reset role"); }
};
const anonLots = await countAs("anon", "", "lots");
check("anon reads no lots", anonLots === 0 || /permission denied/.test(String(anonLots)), String(anonLots));
check("self-signed-up user without profile reads no lots", (await countAs("authenticated", "00000000-0000-0000-0000-0000000000ff", "lots")) === 0);
check("staff user reads lots", (await countAs("authenticated", users.WM, "lots")) > 0);
await db.exec(`select set_config('app.uid', '${users.WM}', false); set role authenticated`);
try { await db.query("update profiles set role = 'QA'"); check("user cannot edit profiles directly", false, "no error"); }
catch (e) { check("user cannot edit profiles directly", /permission denied/.test(e.message), e.message); }
finally { await db.exec("reset role"); }

await as("WM");
await db.query("select allocate_order('ORD-1002', $1::jsonb)", [JSON.stringify([{ line_id: "OL-1002-1", lot_id: "LOT-AMB001-A" }])]);
await as("QA");
await db.query("select change_lot_status('LOT-AMB001-A', 'quarantine', 'alarm in zone A')");
await as("WS");
await expectError("dispatch refuses a lot quarantined after allocation", "select dispatch_order('ORD-1002', 20, 'S-2', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1002-1", lot_id: "LOT-AMB001-A" }])], /^BLOCKED: .*cách ly|^BLOCKED: .*quarantine/);
await as("WM");
await expectError("null allocation list refused", "select allocate_order('ORD-1003', null)", [], /^INVALID/);
check("order stays created after refused null allocation",
  (await db.query("select status from delivery_orders where order_id = 'ORD-1003'")).rows[0].status === "created");
await expectError("duplicate line in allocation refused", "select allocate_order('ORD-1005', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1005-1", lot_id: "LOT-CHI001-A" }, { line_id: "OL-1005-1", lot_id: "LOT-CHI001-A" }])], /^INVALID/);
await expectError("no 納品期限 agreement blocks direct allocation", "select allocate_order('ORD-1004', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1004-1", lot_id: "LOT-CHI004-A" }])], /^BLOCKED: .*thoả thuận/);
await db.query("insert into lots (lot_id, sku_id, supplier_id, supplier_lot, production_date, expiry_date, qty_received, qty_available, location, status) " +
  "values ('LOT-AMB003-OLD', 'AMB-003', 'SUP-004', 'K-1', current_date - 300, current_date + 60, 50, 50, 'A-09', 'available')");
await expectError("1/3 delivery window blocks direct allocation", "select allocate_order('ORD-1005', $1::jsonb)",
  [JSON.stringify([{ line_id: "OL-1005-1", lot_id: "LOT-CHI001-A" }, { line_id: "OL-1005-2", lot_id: "LOT-AMB003-OLD" }])], /^BLOCKED: .*納品期限/);
await as("QA");
await expectError("status change on missing lot is INVALID", "select change_lot_status('LOT-NOPE', 'quarantine', 'x')", [], /^INVALID/);
await as("WS");
await expectError("duplicate lot id on inbound is DUPLICATE", "select receive_inbound('IL-03-1','LOT-AMB003-A','S',current_date,current_date+90,5,20,true,'A-1','Niigata')", [], /^DUPLICATE/);

const failed = results.filter((r) => !r.ok).length;
console.log("\n" + (results.length - failed) + "/" + results.length + " passed");
process.exit(failed ? 1 : 0);
