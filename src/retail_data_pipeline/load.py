"""Load the raw CSVs into a DuckDB ``raw`` schema — the warehouse landing zone."""

from __future__ import annotations

from pathlib import Path

import duckdb

RAW_TABLES = ("customers", "products", "orders", "order_items")


def load(raw_dir: Path, warehouse: Path) -> dict[str, int]:
    """Create/replace ``raw.<table>`` from each CSV. Returns row counts."""
    warehouse.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(warehouse))
    try:
        con.execute("CREATE SCHEMA IF NOT EXISTS raw")
        counts: dict[str, int] = {}
        for table in RAW_TABLES:  # table names are a fixed allow-list, not user input
            csv_path = raw_dir / f"{table}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"missing source file: {csv_path}")
            con.execute(
                f"CREATE OR REPLACE TABLE raw.{table} AS "
                "SELECT * FROM read_csv_auto(?, header = true)",
                [str(csv_path)],
            )
            counts[table] = con.execute(f"SELECT count(*) FROM raw.{table}").fetchone()[0]
        return counts
    finally:
        con.close()
