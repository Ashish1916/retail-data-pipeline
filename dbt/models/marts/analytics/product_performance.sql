-- Units sold and revenue per product (completed orders only).
select
    p.product_id,
    p.product_name,
    p.category,
    coalesce(
        sum(case when f.order_status = 'completed' then f.quantity end), 0
    ) as units_sold,
    coalesce(
        sum(case when f.order_status = 'completed' then f.line_revenue end), 0
    ) as revenue
from {{ ref('dim_products') }} as p
left join {{ ref('fct_order_items') }} as f
    on p.product_id = f.product_id
group by p.product_id, p.product_name, p.category
