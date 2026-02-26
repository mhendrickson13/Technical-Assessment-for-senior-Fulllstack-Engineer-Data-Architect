with line_items as (
    select * from {{ ref('stg_line_items') }}
),

line_calculations as (
    select
        line_item_id,
        invoice_id,
        description,
        quantity,
        unit_price,
        tax_rate,
        round(quantity * unit_price, 2)                              as line_subtotal,
        round(quantity * unit_price * tax_rate, 2)                   as line_tax,
        round(quantity * unit_price, 2) + round(quantity * unit_price * tax_rate, 2) as line_total
    from line_items
),

invoice_totals as (
    select
        invoice_id,
        count(*)                                as line_item_count,
        sum(line_subtotal)                      as subtotal,
        sum(line_tax)                           as tax_amount,
        sum(line_total)                         as total_amount
    from line_calculations
    group by invoice_id
)

select * from invoice_totals
