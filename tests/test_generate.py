import csv

from retail_data_pipeline.generate import generate


def test_generate_writes_all_tables(tmp_path):
    counts = generate(tmp_path, n_customers=10, n_products=5, n_orders=20)
    for name in ("customers", "products", "orders", "order_items"):
        assert (tmp_path / f"{name}.csv").exists()
    assert counts["customers"] == 10
    assert counts["products"] == 5
    assert counts["orders"] == 20
    assert counts["order_items"] >= counts["orders"]  # >= 1 line per order


def test_generate_is_deterministic(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    generate(a, seed=7, n_orders=15)
    generate(b, seed=7, n_orders=15)
    for name in ("customers", "products", "orders", "order_items"):
        assert (a / f"{name}.csv").read_text() == (b / f"{name}.csv").read_text()


def test_order_items_reference_valid_parents(tmp_path):
    generate(tmp_path, n_orders=30, n_products=8, n_customers=12)
    order_ids = {r["order_id"] for r in csv.DictReader((tmp_path / "orders.csv").open())}
    product_ids = {r["product_id"] for r in csv.DictReader((tmp_path / "products.csv").open())}
    for row in csv.DictReader((tmp_path / "order_items.csv").open()):
        assert row["order_id"] in order_ids
        assert row["product_id"] in product_ids
