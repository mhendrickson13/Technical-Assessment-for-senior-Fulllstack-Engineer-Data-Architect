import { useCallback, useEffect, useRef, useState } from "react";
import { fetchInvoiceLedger } from "../api/invoices";
import type { InvoiceLedgerEntry } from "../types/invoice";

interface UseInvoiceLedgerResult {
  readonly invoices: readonly InvoiceLedgerEntry[];
  readonly count: number;
  readonly loading: boolean;
  readonly error: string | null;
  readonly refetch: () => void;
}

export function useInvoiceLedger(): UseInvoiceLedgerResult {
  const [invoices, setInvoices] = useState<readonly InvoiceLedgerEntry[]>([]);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const fetchData = useCallback(async () => {
    abortControllerRef.current?.abort();
    const controller = new AbortController();
    abortControllerRef.current = controller;

    setLoading(true);
    setError(null);
    try {
      const response = await fetchInvoiceLedger(controller.signal);
      if (!controller.signal.aborted) {
        setInvoices(response.data);
        setCount(response.count);
      }
    } catch (err) {
      if (controller.signal.aborted) return;
      const message =
        err instanceof Error ? err.message : "An unexpected error occurred";
      setError(message);
      setInvoices([]);
      setCount(0);
    } finally {
      if (!controller.signal.aborted) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    void fetchData();
    return () => {
      abortControllerRef.current?.abort();
    };
  }, [fetchData]);

  return { invoices, count, loading, error, refetch: fetchData };
}
