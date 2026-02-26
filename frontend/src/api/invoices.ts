import type { InvoiceLedgerResponse } from "../types/invoice";

const API_BASE = "/v1";

function isInvoiceLedgerResponse(
  value: unknown
): value is InvoiceLedgerResponse {
  if (typeof value !== "object" || value === null) return false;
  const obj = value as Record<string, unknown>;
  return Array.isArray(obj.data) && typeof obj.count === "number";
}

export async function fetchInvoiceLedger(
  signal?: AbortSignal
): Promise<InvoiceLedgerResponse> {
  const response = await fetch(`${API_BASE}/invoices`, { signal });

  if (!response.ok) {
    throw new Error(
      `API error: ${response.status} ${response.statusText}`
    );
  }

  const json: unknown = await response.json();

  if (!isInvoiceLedgerResponse(json)) {
    throw new Error("Contract violation: response does not match expected shape");
  }

  return json;
}
