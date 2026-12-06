import { NextResponse } from "next/server";
import { requireSignedInUser } from "@/lib/api/require-signed-in-user";

export async function GET() {
  const auth = await requireSignedInUser();
  if ("failure" in auth) return auth.failure;
  return NextResponse.json(auth.profile);
}
