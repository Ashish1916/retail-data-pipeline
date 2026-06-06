-- Singular data-quality test: line revenue must never be negative.
-- dbt treats any returned rows as a failure.
select
    order_item_id,
    line_revenue
from {{ ref('fct_order_items') }}
where line_revenue < 0
