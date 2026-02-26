with source as (
    select * from {{ ref('raw_line_items') }}
),

staged as (
    select
        cast(line_item_id as varchar)       as line_item_id,
        cast(invoice_id as varchar)         as invoice_id,
        cast(description as varchar)        as description,
        cast(quantity as integer)           as quantity,
        cast(unit_price as decimal(12,2))   as unit_price,
        cast(tax_rate as decimal(6,4))      as tax_rate
    from source
)

select * from staged
