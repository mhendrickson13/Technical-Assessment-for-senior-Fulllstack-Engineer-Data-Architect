with invoices as (
    select * from {{ ref('stg_invoices') }}
),

customers as (
    select * from {{ ref('stg_customers') }}
),

invoice_totals as (
    select * from {{ ref('int_invoice_totals') }}
),

payment_summary as (
    select * from {{ ref('int_payment_summary') }}
),

final as (
    select
        inv.invoice_id,
        inv.invoice_number,
        inv.customer_id,
        cust.customer_name,
        cust.customer_email,
        inv.issue_date,
        inv.due_date,
        totals.line_item_count,
        totals.subtotal,
        totals.tax_amount,
        totals.total_amount,
        coalesce(pay.total_paid, 0)                                 as total_paid,
        round(totals.total_amount - coalesce(pay.total_paid, 0), 2) as balance_due,
        coalesce(pay.payment_count, 0)                              as payment_count,
        pay.last_payment_date,
        inv.status,
        inv.notes,
        inv.created_at,
        inv.updated_at

    from invoices inv
    inner join customers cust
        on inv.customer_id = cust.customer_id
    inner join invoice_totals totals
        on inv.invoice_id = totals.invoice_id
    left join payment_summary pay
        on inv.invoice_id = pay.invoice_id
)

select * from final
order by issue_date desc, invoice_number desc
