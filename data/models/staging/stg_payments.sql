with source as (
    select * from {{ ref('raw_payments') }}
),

staged as (
    select
        cast(payment_id as varchar)         as payment_id,
        cast(invoice_id as varchar)         as invoice_id,
        cast(payment_date as date)          as payment_date,
        cast(amount_paid as decimal(12,2))  as amount_paid,
        cast(payment_method as varchar)     as payment_method,
        cast(reference_number as varchar)   as reference_number
    from source
)

select * from staged
