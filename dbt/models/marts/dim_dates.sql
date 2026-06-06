-- Date dimension spanning the observed order date range.
with bounds as (
    select min(order_date) as start_date, max(order_date) as end_date
    from {{ ref('stg_orders') }}
),

spine as (
    select cast(unnest(
        range(start_date, end_date + interval 1 day, interval 1 day)
    ) as date) as date_day
    from bounds
)

select
    date_day,
    extract(year from date_day) as year,
    extract(month from date_day) as month,
    extract(day from date_day) as day_of_month,
    strftime(date_day, '%Y-%m') as year_month,
    isodow(date_day) as iso_weekday
from spine
