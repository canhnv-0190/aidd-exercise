"use client";
import { useCallback, useEffect, useState } from "react";
import { callApi } from "@/lib/client/call-api";

// Loads an API route when the URL changes; reload() fetches again after a write.
export function useApiData<T>(url: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback((isCancelled: () => boolean) =>
    callApi<T>(url)
      .then((result) => { if (!isCancelled()) { setData(result); setError(null); } })
      .catch((e: Error) => { if (!isCancelled()) setError(e.message); })
      .finally(() => { if (!isCancelled()) setLoading(false); }), [url]);

  useEffect(() => {
    let cancelled = false;
    void load(() => cancelled);
    return () => { cancelled = true; };
  }, [load]);

  const reload = useCallback(() => load(() => false), [load]);
  return { data, error, loading, reload };
}
