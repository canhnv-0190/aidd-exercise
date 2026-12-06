"use client";
import { useState, type FormEvent } from "react";
import { callApi } from "@/lib/client/call-api";
import { Button, Field, Message, inputClass } from "@/components/ui-primitives";

function EyeIcon({ crossed }: { crossed: boolean }) {
  return (
    <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" />
      <circle cx="12" cy="12" r="3" />
      {crossed && <path d="M3 3l18 18" />}
    </svg>
  );
}

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await callApi("/api/auth/login", { method: "POST", json: { email, password } });
      window.location.href = "/";
    } catch (e) {
      setError((e as Error).message);
      setBusy(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center p-4">
      <form onSubmit={submit} className="w-full max-w-sm rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h1 className="mb-5 text-xl font-semibold">Kho lạnh Yuki</h1>
        {error && <Message kind="error">{error}</Message>}
        <div className="space-y-4">
          <Field label="Email" required>
            <input className={inputClass} type="email" autoComplete="username" required placeholder="ten@congty.vn"
              value={email} onChange={(e) => setEmail(e.target.value)} />
          </Field>
          <Field label="Mật khẩu" required>
            <div className="relative">
              <input className={inputClass + " pr-10"} type={showPassword ? "text" : "password"} autoComplete="current-password" required
                placeholder="Nhập mật khẩu" value={password} onChange={(e) => setPassword(e.target.value)} />
              <button type="button" onClick={() => setShowPassword((v) => !v)}
                className="absolute inset-y-0 right-0 flex w-10 items-center justify-center text-slate-500 hover:text-slate-800"
                aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"} aria-pressed={showPassword}>
                <EyeIcon crossed={showPassword} />
              </button>
            </div>
          </Field>
          <Button type="submit" loading={busy} disabled={busy} className="w-full">{busy ? "Đang đăng nhập…" : "Đăng nhập"}</Button>
        </div>
      </form>
    </main>
  );
}
