with source as (
    select * from {{ ref('raw_customers') }}
),

staged as (
    select
        cast(customer_id as varchar)        as customer_id,
        cast(customer_name as varchar)      as customer_name,
        cast(customer_email as varchar)     as customer_email,
        cast(billing_address as varchar)    as billing_address,
        cast(created_at as timestamp)       as created_at
    from source
)

select * from staged
