with source as (
    select * from {{ ref('raw_invoices') }}
),

staged as (
    select
        cast(invoice_id as varchar)         as invoice_id,
        cast(customer_id as varchar)        as customer_id,
        cast(invoice_number as varchar)     as invoice_number,
        cast(issue_date as date)            as issue_date,
        cast(due_date as date)              as due_date,
        cast(lower(status) as varchar)      as status,
        cast(notes as varchar)              as notes,
        cast(created_at as timestamp)       as created_at,
        cast(updated_at as timestamp)       as updated_at
    from source
)

select * from staged
