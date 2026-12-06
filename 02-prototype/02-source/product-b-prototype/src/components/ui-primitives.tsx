import type { ButtonHTMLAttributes, ReactNode } from "react";

export function PageTitle({ title, subtitle }: { title: string; subtitle?: string }) {
  return (
    <header className="mb-6">
      <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
      {subtitle && <p className="mt-1 text-sm text-slate-600">{subtitle}</p>}
    </header>
  );
}

export function Card({ title, children, className = "" }: { title?: string; children: ReactNode; className?: string }) {
  return (
    <section className={"rounded-lg border border-slate-200 bg-white p-5 shadow-sm " + className}>
      {title && <h2 className="mb-3 text-base font-semibold text-slate-800">{title}</h2>}
      {children}
    </section>
  );
}

const TONES = {
  gray: "bg-slate-100 text-slate-700", green: "bg-emerald-100 text-emerald-800", red: "bg-red-100 text-red-800",
  amber: "bg-amber-100 text-amber-800", blue: "bg-sky-100 text-sky-800",
};
export function Badge({ tone = "gray", children }: { tone?: keyof typeof TONES; children: ReactNode }) {
  return <span className={"inline-block rounded px-2 py-0.5 text-xs font-medium " + TONES[tone]}>{children}</span>;
}

export function Spinner({ className = "h-4 w-4" }: { className?: string }) {
  return (
    <svg className={"animate-spin " + className} viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" className="opacity-25" />
      <path d="M22 12a10 10 0 0 0-10-10" stroke="currentColor" strokeWidth="4" strokeLinecap="round" />
    </svg>
  );
}

export function Button({ variant = "primary", className = "", loading = false, children, ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "danger"; loading?: boolean }) {
  const styles = {
    primary: "bg-sky-700 text-white hover:bg-sky-800",
    secondary: "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50",
    danger: "bg-red-700 text-white hover:bg-red-800",
  }[variant];
  return (
    <button className={"inline-flex items-center justify-center gap-2 rounded-md px-3 py-1.5 text-sm font-medium disabled:cursor-not-allowed disabled:opacity-50 " + styles + " " + className}
      aria-busy={loading || undefined} {...props}>
      {loading && <Spinner />}
      {children}
    </button>
  );
}

export function Message({ kind, children }: { kind: "error" | "success" | "info"; children: ReactNode }) {
  const styles = { error: "border-red-300 bg-red-50 text-red-800", success: "border-emerald-300 bg-emerald-50 text-emerald-800", info: "border-sky-300 bg-sky-50 text-sky-800" }[kind];
  return <div role={kind === "error" ? "alert" : "status"} className={"mb-4 rounded-md border px-3 py-2 text-sm " + styles}>{children}</div>;
}

export function Field({ label, children, hint, required }: { label: string; children: ReactNode; hint?: string; required?: boolean }) {
  return (
    <label className="block text-sm">
      <span className="mb-1 block font-medium text-slate-700">
        {label}{required && <span className="ml-0.5 text-red-600" aria-hidden="true">*</span>}
      </span>
      {children}
      {hint && <span className="mt-1 block text-xs text-slate-500">{hint}</span>}
    </label>
  );
}

export const inputClass = "w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:border-sky-600 focus:outline-none focus:ring-1 focus:ring-sky-600";

// Page skeleton shown while an API call is in flight: grey placeholder blocks shaped like a card with a table.
export function Loading() {
  return (
    <div role="status" aria-live="polite" className="animate-pulse space-y-4">
      <span className="sr-only">Đang tải dữ liệu…</span>
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[0, 1, 2, 3].map((i) => <div key={i} className="h-20 rounded-lg bg-slate-200" />)}
      </div>
      <div className="space-y-3 rounded-lg border border-slate-200 bg-white p-5">
        <div className="h-4 w-1/3 rounded bg-slate-200" />
        {[0, 1, 2, 3, 4].map((i) => <div key={i} className="h-3 rounded bg-slate-100" />)}
      </div>
    </div>
  );
}

export const BAND_LABEL: Record<string, string> = { AMBIENT: "Thường", CHILLED: "Lạnh", FROZEN: "Đông" };
export const STATUS_LABEL: Record<string, string> = {
  available: "Có thể xuất", quarantine: "Cách ly", scrapped: "Đã huỷ",
  created: "Chờ phân bổ", allocated: "Đã phân bổ", dispatched: "Đã xuất",
};

export function formatDateTime(value: string) {
  return new Date(value).toLocaleString("vi-VN", { timeZone: "Asia/Tokyo", dateStyle: "short", timeStyle: "short" });
}
