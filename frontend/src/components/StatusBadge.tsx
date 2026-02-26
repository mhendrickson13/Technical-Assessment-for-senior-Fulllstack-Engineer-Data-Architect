import type { InvoiceLedgerEntry } from "../types/invoice";
import { statusClassName } from "../utils/formatters";

interface StatusBadgeProps {
  readonly status: InvoiceLedgerEntry["status"];
}

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <span className={`badge ${statusClassName(status)}`}>
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}
