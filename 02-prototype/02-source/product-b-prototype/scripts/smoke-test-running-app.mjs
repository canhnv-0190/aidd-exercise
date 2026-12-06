// End-to-end smoke test against a running app and the real Supabase project.
// Run: npm run smoke [-- http://localhost:3000]. It writes (allocates and dispatches ORD-1001):
// run `npm run setup:db` afterwards to reset the demo data.
const base = process.argv[2] ?? "http://localhost:3000";
const results = [];
const check = (name, ok, detail = "") => { results.push(ok); console.log((ok ? "PASS " : "FAIL ") + name + (detail ? " — " + detail : "")); };

async function session(email) {
  const jar = new Map();
  const send = async (path, init = {}) => {
    const response = await fetch(base + path, {
      ...init, redirect: "manual",
      headers: { ...(init.json ? { "Content-Type": "application/json" } : {}), cookie: [...jar].map(([k, v]) => k + "=" + v).join("; ") },
      body: init.json ? JSON.stringify(init.json) : init.body,
    });
    for (const c of response.headers.getSetCookie()) { const [pair] = c.split(";"); const i = pair.indexOf("="); jar.set(pair.slice(0, i), pair.slice(i + 1)); }
    const text = await response.text();
    let body; try { body = JSON.parse(text); } catch { body = text; }
    return { status: response.status, body, location: response.headers.get("location") };
  };
  if (email) {
    const login = await send("/api/auth/login", { method: "POST", json: { email, password: process.env.DEMO_PASSWORD } });
    check("login " + email, login.status === 200, String(login.status));
  }
  return send;
}

// 1. Strangers see nothing
const stranger = await session(null);
const page = await stranger("/");
check("stranger opening / is redirected to /login", page.status === 307 && page.location?.endsWith("/login"), page.status + " " + page.location);
check("stranger calling API gets 401", (await stranger("/api/orders")).status === 401);
const rest = await fetch(process.env.NEXT_PUBLIC_SUPABASE_URL + "/rest/v1/lots?select=lot_id", { headers: { apikey: process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY } });
const restBody = await rest.json().catch(() => null);
check("Supabase REST with public key returns no lots", !rest.ok || (Array.isArray(restBody) && restBody.length === 0), rest.status + " " + JSON.stringify(restBody).slice(0, 80));
check("wrong password refused", (await (await session(null))("/api/auth/login", { method: "POST", json: { email: "wm@demo.coldchain.local", password: "wrong-password" } })).status === 401);

// 2. Warehouse manager: dashboard, 日付逆転 evaluation, allocation
const wm = await session("wm@demo.coldchain.local");
const dash = await wm("/api/dashboard");
check("dashboard reads real data", dash.status === 200 && dash.body.orders?.created >= 1, JSON.stringify(dash.body).slice(0, 120));
const order = await wm("/api/orders/ORD-1001");
const lots = order.body.lines?.[0]?.lots ?? [];
const lotA = lots.find((l) => l.lot_id === "LOT-CHI002-A");
const lotB = lots.find((l) => l.lot_id === "LOT-CHI002-B");
check("ORD-1001: LOT-CHI002-A flagged 日付逆転", lotA?.dateReversal === true, lotA?.blocks?.join("; "));
check("ORD-1001: LOT-CHI002-B suggested by FEFO", lotB?.suggested === true);
const blocked = await wm("/api/orders/ORD-1001/allocation", { method: "POST", json: { allocations: [{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-A" }] } });
check("allocating the reversed lot is refused (409)", blocked.status === 409, blocked.body.error);
const ws = await session("ws@demo.coldchain.local");
check("WS cannot allocate (403)", (await ws("/api/orders/ORD-1001/allocation", { method: "POST", json: { allocations: [{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }] } })).status === 403);
const ok = await wm("/api/orders/ORD-1001/allocation", { method: "POST", json: { allocations: [{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }] } });
check("WM allocates LOT-CHI002-B", ok.status === 200, JSON.stringify(ok.body));

// 3. Outbound check by warehouse staff
const wrong = await ws("/api/orders/ORD-1001/dispatch", { method: "POST", json: { vehicle_temp: 3, seal_no: "S-1", scans: [{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-A" }] } });
check("dispatch with wrong scanned lot refused", wrong.status === 409, wrong.body.error);
const warm = await ws("/api/orders/ORD-1001/dispatch", { method: "POST", json: { vehicle_temp: 8, seal_no: "S-1", scans: [{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }] } });
check("dispatch with warm truck refused", warm.status === 409, warm.body.error);
const sent = await ws("/api/orders/ORD-1001/dispatch", { method: "POST", json: { vehicle_temp: 3, seal_no: "S-1", scans: [{ line_id: "OL-1001-1", lot_id: "LOT-CHI002-B" }] } });
check("dispatch succeeds", sent.status === 200, JSON.stringify(sent.body));
const history = await wm("/api/shipment-history?customer=CUS-003");
check("history now holds the new delivery", history.body.history?.some((h) => h.order_id === "ORD-1001"));

// 4. QA: alarm import is QA/WM only; WS gets 403
const qa = await session("qa@demo.coldchain.local");
check("QA reads alarm queue", (await qa("/api/alarms")).status === 200);
const form = new FormData();
form.append("file", new Blob(["device_id,recorded_at,value_c\nDL-C01,2026-12-05T00:00:00Z,9\n"], { type: "text/csv" }), "x.csv");
check("WS cannot import logger CSV (403)", (await ws("/api/alarms/import", { method: "POST", body: form })).status === 403);

const failed = results.filter((r) => !r).length;
console.log("\n" + (results.length - failed) + "/" + results.length + " passed");
process.exit(failed ? 1 : 0);
