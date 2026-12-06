"use client";
import { createContext, useContext } from "react";
import type { Profile } from "@/lib/api/require-signed-in-user";

export const CurrentUserContext = createContext<Profile | null>(null);

export function useCurrentUser() {
  return useContext(CurrentUserContext);
}

export const ROLE_LABEL: Record<string, string> = { WM: "Quản lý kho", WS: "Nhân viên kho", QA: "Chất lượng (QA)" };
