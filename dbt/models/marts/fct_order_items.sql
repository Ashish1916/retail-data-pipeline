-- Central fact table. Grain: one row per order line item.
-- Joins line items to their order header to denormalize order-level attributes.
select
    oi.order_item_id,
    oi.order_id,
    o.order_date,
    o.customer_id,
    oi.product_id,
    o.order_status,
    oi.quantity,
    oi.unit_price,
    oi.line_revenue
from {{ ref('stg_order_items') }} as oi
inner join {{ ref('stg_orders') }} as o
    on oi.order_id = o.order_id
