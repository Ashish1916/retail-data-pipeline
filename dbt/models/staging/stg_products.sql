-- Clean + typecast raw products.
select
    product_id,
    product_name,
    category,
    cast(unit_price as double) as list_price
from {{ source('raw', 'products') }}
