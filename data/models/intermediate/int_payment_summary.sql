with payments as (
    select * from {{ ref('stg_payments') }}
),

payment_summary as (
    select
        invoice_id,
        count(*)                                as payment_count,
        sum(amount_paid)                        as total_paid,
        max(payment_date)                       as last_payment_date,
        min(payment_date)                       as first_payment_date
    from payments
    group by invoice_id
)

select * from payment_summary
