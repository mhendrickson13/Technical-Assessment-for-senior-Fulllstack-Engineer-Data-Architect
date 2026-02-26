import type { InvoiceLedgerEntry } from "../types/invoice";
import { InvoiceRow } from "./InvoiceRow";

interface InvoiceTableProps {
  readonly invoices: readonly InvoiceLedgerEntry[];
}

export function InvoiceTable({ invoices }: InvoiceTableProps) {
  if (invoices.length === 0) {
    return (
      <div className="empty-state">
        <p>No invoices found.</p>
      </div>
    );
  }

  return (
    <div className="table-container">
      <table className="invoice-table">
        <thead>
          <tr>
            <th>Invoice #</th>
            <th>Customer</th>
            <th>Issue Date</th>
            <th>Due Date</th>
            <th className="cell-number">Items</th>
            <th className="cell-currency">Subtotal</th>
            <th className="cell-currency">Tax</th>
            <th className="cell-currency">Total</th>
            <th className="cell-currency">Paid</th>
            <th className="cell-currency">Balance</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {invoices.map((invoice) => (
            <InvoiceRow key={invoice.invoice_id} invoice={invoice} />
          ))}
        </tbody>
      </table>
    </div>
  );
}
