-- Clean raw order line items and derive line revenue.
select
    order_item_id,
    order_id,
    product_id,
    quantity,
    cast(unit_price as double) as unit_price,
    quantity * cast(unit_price as double) as line_revenue
from {{ source('raw', 'order_items') }}
