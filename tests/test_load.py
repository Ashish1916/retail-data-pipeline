import duckdb
import pytest

from retail_data_pipeline.generate import generate
from retail_data_pipeline.load import RAW_TABLES, load


def test_load_creates_raw_tables(tmp_path):
    raw = tmp_path / "raw"
    counts = generate(raw, n_customers=10, n_products=5, n_orders=20)
    warehouse = tmp_path / "wh.duckdb"

    loaded = load(raw, warehouse)

    assert set(loaded) == set(RAW_TABLES)
    assert loaded["orders"] == counts["orders"]

    # verify the data is actually queryable from a fresh connection
    con = duckdb.connect(str(warehouse))
    try:
        n_customers = con.execute("select count(*) from raw.customers").fetchone()[0]
    finally:
        con.close()
    assert n_customers == counts["customers"]


def test_load_missing_source_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load(tmp_path / "does-not-exist", tmp_path / "wh.duckdb")
