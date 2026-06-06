"""Deterministic synthetic e-commerce source data.

A real pipeline starts from messy source systems; here we synthesize four source
tables (customers, products, orders, order_items) with a fixed seed so the output
is byte-for-byte reproducible and the dbt tests are stable in CI.
"""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

COUNTRIES = ["US", "UK", "DE", "IN", "CA", "AU"]
CATEGORIES = ["Electronics", "Home", "Apparel", "Sports", "Books", "Toys"]
# weighted toward 'completed' so revenue marts have signal
STATUSES = ["completed", "completed", "completed", "pending", "cancelled", "refunded"]


def _write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def generate(
    out_dir: Path,
    *,
    n_customers: int = 200,
    n_products: int = 60,
    n_orders: int = 2000,
    seed: int = 42,
    start: str = "2024-01-01",
    span_days: int = 365,
) -> dict[str, int]:
    """Write four source CSVs to ``out_dir``. Returns row counts per table."""
    rng = random.Random(seed)
    out_dir.mkdir(parents=True, exist_ok=True)
    start_date = date.fromisoformat(start)

    customers = [
        {
            "customer_id": i,
            "name": f"Customer {i}",
            "email": f"customer{i}@example.com",
            "country": rng.choice(COUNTRIES),
            "signup_date": (start_date + timedelta(days=rng.randint(0, span_days))).isoformat(),
        }
        for i in range(1, n_customers + 1)
    ]

    products = [
        {
            "product_id": i,
            "product_name": f"Product {i}",
            "category": rng.choice(CATEGORIES),
            "unit_price": round(rng.uniform(5.0, 500.0), 2),
        }
        for i in range(1, n_products + 1)
    ]
    price_of = {p["product_id"]: p["unit_price"] for p in products}

    orders: list[dict] = []
    order_items: list[dict] = []
    item_id = 0
    for order_id in range(1, n_orders + 1):
        order_date = start_date + timedelta(days=rng.randint(0, span_days))
        orders.append(
            {
                "order_id": order_id,
                "customer_id": rng.randint(1, n_customers),
                "order_date": order_date.isoformat(),
                "status": rng.choice(STATUSES),
            }
        )
        for _ in range(rng.randint(1, 5)):  # 1-5 line items per order
            item_id += 1
            product_id = rng.randint(1, n_products)
            order_items.append(
                {
                    "order_item_id": item_id,
                    "order_id": order_id,
                    "product_id": product_id,
                    "quantity": rng.randint(1, 4),
                    "unit_price": price_of[product_id],
                }
            )

    _write_csv(out_dir / "customers.csv", customers)
    _write_csv(out_dir / "products.csv", products)
    _write_csv(out_dir / "orders.csv", orders)
    _write_csv(out_dir / "order_items.csv", order_items)

    return {
        "customers": len(customers),
        "products": len(products),
        "orders": len(orders),
        "order_items": len(order_items),
    }
