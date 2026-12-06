"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import type { Profile } from "@/lib/api/require-signed-in-user";
import { callApi } from "@/lib/client/call-api";
import { useApiData } from "@/lib/client/use-api-data";
import { CurrentUserContext, ROLE_LABEL } from "@/components/current-user-context";
import { Loading, Message } from "@/components/ui-primitives";

const NAV = [
  { href: "/", label: "Tổng quan" },
  { href: "/inbound", label: "Kiểm hàng nhập" },
  { href: "/inventory", label: "Tồn kho & cách ly" },
  { href: "/orders", label: "Đơn xuất & phân bổ" },
  { href: "/alarms", label: "Cảnh báo nhiệt độ" },
  { href: "/history", label: "Lịch sử giao hàng" },
];

export function AppShellWithSidebar({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { data: me, error } = useApiData<Profile>("/api/me");

  async function logout() {
    await callApi("/api/auth/logout", { method: "POST" }).catch(() => undefined);
    window.location.href = "/login";
  }

  const isActive = (href: string) => (href === "/" ? pathname === "/" : pathname.startsWith(href) ||
    (href === "/orders" && pathname.startsWith("/outbound")));

  return (
    <div className="flex min-h-screen">
      <aside className="flex w-60 shrink-0 flex-col bg-slate-900 text-slate-100">
        <div className="border-b border-slate-700 px-5 py-4">
          <p className="font-semibold">Kho lạnh Yuki</p>
        </div>
        <nav className="flex-1 py-3">
          {NAV.map((item) => (
            <Link key={item.href} href={item.href}
              className={"block px-5 py-2 text-sm " + (isActive(item.href) ? "bg-slate-700 font-medium text-white" : "text-slate-300 hover:bg-slate-800")}>
              {item.label}
            </Link>
          ))}
        </nav>
        <div className="border-t border-slate-700 px-5 py-4 text-sm">
          {me && (<><p className="font-medium">{me.full_name}</p><p className="text-xs text-slate-400">{ROLE_LABEL[me.role]} · {me.email}</p></>)}
          <button onClick={logout} className="mt-2 text-xs text-sky-300 hover:underline">Đăng xuất</button>
        </div>
      </aside>
      <main className="min-w-0 flex-1 p-8">
        {error && <Message kind="error">{error}</Message>}
        {me ? <CurrentUserContext.Provider value={me}>{children}</CurrentUserContext.Provider> : !error && <Loading />}
      </main>
    </div>
  );
}
