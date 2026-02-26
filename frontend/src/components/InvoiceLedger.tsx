import { useInvoiceLedger } from "../hooks/useInvoiceLedger";
import { InvoiceTable } from "./InvoiceTable";

export function InvoiceLedger() {
  const { invoices, count, loading, error, refetch } = useInvoiceLedger();

  return (
    <main className="ledger-container">
      <header className="ledger-header">
        <div>
          <h1>Invoice Ledger</h1>
          {!loading && !error && (
            <p className="ledger-count">
              {count} invoice{count !== 1 ? "s" : ""}
            </p>
          )}
        </div>
        <button
          className="btn-refresh"
          onClick={() => void refetch()}
          disabled={loading}
        >
          {loading ? "Loading…" : "Refresh"}
        </button>
      </header>

      {error && (
        <div className="error-banner" role="alert">
          <strong>Error:</strong> {error}
        </div>
      )}

      {loading && !error && (
        <div className="loading-state">
          <p>Loading invoice data…</p>
        </div>
      )}

      {!loading && !error && <InvoiceTable invoices={invoices} />}
    </main>
  );
}
