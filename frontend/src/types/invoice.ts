export interface InvoiceLedgerEntry {
  readonly invoice_id: string;
  readonly invoice_number: string;
  readonly customer_id: string;
  readonly customer_name: string;
  readonly customer_email: string;
  readonly issue_date: string;
  readonly due_date: string;
  readonly line_item_count: number;
  readonly subtotal: number;
  readonly tax_amount: number;
  readonly total_amount: number;
  readonly total_paid: number;
  readonly balance_due: number;
  readonly payment_count: number;
  readonly last_payment_date: string | null;
  readonly status: "paid" | "pending" | "overdue" | "cancelled";
  readonly notes: string | null;
  readonly created_at: string;
  readonly updated_at: string;
}

export interface InvoiceLedgerResponse {
  readonly data: readonly InvoiceLedgerEntry[];
  readonly count: number;
}
