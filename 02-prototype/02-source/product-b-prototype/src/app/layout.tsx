import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Kho lạnh Yuki",
  description: "Prototype hệ thống quản lý kho lạnh (dữ liệu mock)",
  robots: { index: false, follow: false },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="vi" className="h-full antialiased">
      <body className="min-h-full">{children}</body>
    </html>
  );
}
