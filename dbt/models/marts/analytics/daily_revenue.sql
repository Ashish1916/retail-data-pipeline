-- Revenue per day from completed orders only.
select
    order_date,
    count(distinct order_id) as orders,
    sum(line_revenue) as revenue
from {{ ref('fct_order_items') }}
where order_status = 'completed'
group by order_date
order by order_date
