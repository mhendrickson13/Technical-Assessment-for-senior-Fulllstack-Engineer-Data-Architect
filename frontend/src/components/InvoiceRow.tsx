import type { InvoiceLedgerEntry } from "../types/invoice";
import { formatCurrency, formatDate } from "../utils/formatters";
import { StatusBadge } from "./StatusBadge";

interface InvoiceRowProps {
  readonly invoice: InvoiceLedgerEntry;
}

export function InvoiceRow({ invoice }: InvoiceRowProps) {
  return (
    <tr>
      <td className="cell-id">{invoice.invoice_number}</td>
      <td>{invoice.customer_name}</td>
      <td>{formatDate(invoice.issue_date)}</td>
      <td>{formatDate(invoice.due_date)}</td>
      <td className="cell-number">{invoice.line_item_count}</td>
      <td className="cell-currency">{formatCurrency(invoice.subtotal)}</td>
      <td className="cell-currency">{formatCurrency(invoice.tax_amount)}</td>
      <td className="cell-currency cell-total">
        {formatCurrency(invoice.total_amount)}
      </td>
      <td className="cell-currency">{formatCurrency(invoice.total_paid)}</td>
      <td className="cell-currency cell-balance">
        {formatCurrency(invoice.balance_due)}
      </td>
      <td>
        <StatusBadge status={invoice.status} />
      </td>
    </tr>
  );
}
