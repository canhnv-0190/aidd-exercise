import { Suspense } from "react";
import { AppShellWithSidebar } from "@/components/app-shell-with-sidebar";
import { Loading } from "@/components/ui-primitives";

// Everything behind login is per-user and read at runtime, so the shell streams in under Suspense.
export default function SignedInLayout({ children }: LayoutProps<"/">) {
  return (
    <Suspense fallback={<div className="p-8"><Loading /></div>}>
      <AppShellWithSidebar>{children}</AppShellWithSidebar>
    </Suspense>
  );
}
