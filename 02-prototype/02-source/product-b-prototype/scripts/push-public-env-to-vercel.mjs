// Sends the two public Supabase variables to the linked Vercel project (production + preview), reading them
// from the local env file so their values never appear on a command line. Secret key and DB URL are NOT sent.
// Run: npm run vercel:env
import { spawnSync } from "node:child_process";

const NAMES = ["NEXT_PUBLIC_SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY"];
for (const name of NAMES) {
  const value = process.env[name];
  if (!value) {
    console.error("Thiếu " + name);
    process.exit(1);
  }
  for (const target of ["production", "preview"]) {
    spawnSync("npx", ["vercel", "env", "rm", name, target, "--yes"], { stdio: "ignore" });
    const result = spawnSync("npx", ["vercel", "env", "add", name, target], { input: value, encoding: "utf8" });
    console.log(name + " → " + target + ": " + (result.status === 0 ? "OK" : "FAIL " + (result.stderr || "").split("\n").filter(Boolean).pop()));
    if (result.status !== 0) process.exitCode = 1;
  }
}
