# retail-data-pipeline

An end-to-end **modern data stack** pipeline: synthetic source data → **DuckDB**
warehouse → **dbt** transformations into a documented **star schema** → analytics
marts, with **data-quality tests** that gate every build and **CI** that runs the
whole thing on every push.

This is the shape of real analytics-engineering work — extract/load, layered dbt
models (staging → marts), tested grains and relationships, and a reproducible build
— in a repo you can clone and run in one command with zero cloud credentials.

## What it demonstrates

- **Layered dbt modeling.** `staging` (clean/typecast views) → `marts` (a star schema
  of dimensions + a fact) → `analytics` (business marts). Clear separation of concerns.
- **A real star schema with a stated grain.** `fct_order_items` is one row per order
  line; `dim_customers`, `dim_products`, `dim_dates` are conformed dimensions.
- **Data quality as a build gate.** `dbt build` runs models *and* tests together —
  uniqueness, not-null, accepted-values, referential `relationships`, and a custom
  singular test (no negative revenue). A failing test fails the build (and CI).
- **Reproducible by design.** A seeded synthetic-data generator means the warehouse —
  and therefore every test — is byte-for-byte identical on every run.
- **One-command, credential-free.** DuckDB is an embedded warehouse; `uv run
  retail-pipeline run` builds everything locally. CI does the same on GitHub Actions.

## Lineage

```
 raw.customers ─┐
 raw.products ──┤   staging (views)            marts (tables)            analytics (tables)
 raw.orders ────┤   stg_customers ─▶ dim_customers ─┐
 raw.order_items┘   stg_products  ─▶ dim_products  ─┤
                    stg_orders     ─▶ dim_dates      ├─▶ fct_order_items ─▶ daily_revenue
                    stg_order_items ─────────────────┘    (grain: order      customer_ltv
                                                            line item)        product_performance
```

## Quickstart

```bash
uv sync                          # install (uv + Python 3.12; pulls DuckDB + dbt)
uv run retail-pipeline run       # generate → load → dbt build (models + tests)
```

That single command:
1. generates four source CSVs (`customers`, `products`, `orders`, `order_items`),
2. loads them into the DuckDB `raw` schema,
3. runs `dbt build`, materializing the models and executing all data-quality tests.

Inspect the warehouse afterward:

```bash
uv run python -c "import duckdb; con=duckdb.connect('data/warehouse.duckdb'); \
print(con.sql('select * from daily_revenue order by revenue desc limit 5'))"
```

Run the layers independently:

```bash
uv run retail-pipeline generate          # just write the source CSVs
uv run retail-pipeline run --skip-dbt     # generate + load, stop before transforms
cd dbt && dbt build --profiles-dir .      # run dbt by hand
```

## Data model

| Model | Layer | Grain |
|-------|-------|-------|
| `stg_*` | staging (view) | one row per source row, cleaned & typed |
| `dim_customers` | mart (table) | one row per customer |
| `dim_products` | mart (table) | one row per product |
| `dim_dates` | mart (table) | one row per calendar day in range |
| `fct_order_items` | mart (table) | **one row per order line item** |
| `daily_revenue` | analytics | one row per day (completed orders) |
| `customer_ltv` | analytics | one row per customer |
| `product_performance` | analytics | one row per product |

## Design decisions

- **DuckDB as the warehouse.** An embedded, columnar OLAP engine — gives a realistic
  warehouse (schemas, SQL, the dbt-duckdb adapter) with zero infrastructure, so the
  project runs anywhere including CI.
- **Fact grain = order line item.** The lowest sensible grain; order- and product-level
  metrics roll up from it without re-modeling.
- **Revenue counts completed orders only.** Encodes a business rule once, in the
  analytics layer, rather than scattering `where status = 'completed'` everywhere.
- **Tests live with the models they describe.** Schema YAML co-locates each model's
  contract (keys, relationships, allowed values) with its SQL.
- **Thin orchestrator, swappable.** `orchestrate.py` runs extract → load → transform+test
  in order; the stage boundaries map 1:1 onto Airflow/Dagster if this graduated to one.

## Project layout

```
src/retail_data_pipeline/
  generate.py     # seeded synthetic source-data generator
  load.py         # CSV -> DuckDB raw schema loader
  orchestrate.py  # generate -> load -> dbt build
  cli.py          # `retail-pipeline generate|load|run`
dbt/
  models/staging/     # stg_* views + source defs + tests
  models/marts/       # dim_* / fct_* star schema + tests
  models/marts/analytics/  # daily_revenue, customer_ltv, product_performance
  tests/              # custom singular data-quality test
tests/                # pytest for the generator + loader
.github/workflows/    # CI: lint, pytest, full pipeline + dbt tests
```

## Tech stack

Python 3.12 · uv · DuckDB · dbt (dbt-duckdb) · pytest · ruff · GitHub Actions
