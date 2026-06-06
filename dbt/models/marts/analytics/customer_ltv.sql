-- Lifetime value per customer (completed-order revenue), including zero-spend customers.
select
    c.customer_id,
    c.country,
    count(distinct f.order_id) as orders,
    coalesce(
        sum(case when f.order_status = 'completed' then f.line_revenue end), 0
    ) as lifetime_revenue
from {{ ref('dim_customers') }} as c
left join {{ ref('fct_order_items') }} as f
    on c.customer_id = f.customer_id
group by c.customer_id, c.country
