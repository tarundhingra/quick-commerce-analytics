from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def get_connection() -> sqlite3.Connection:
    """Load the committed CSV files into an in-memory SQLite database."""
    orders_path = ROOT / "data" / "orders.csv"
    items_path = ROOT / "data" / "order_items.csv"

    if not orders_path.exists() or not items_path.exists():
        raise FileNotFoundError(
            "Dataset files are missing. Run `python generate_data.py` from the project root."
        )

    orders = pd.read_csv(orders_path)
    order_items = pd.read_csv(items_path)

    conn = sqlite3.connect(":memory:", check_same_thread=False)
    orders.to_sql("orders", conn, index=False, if_exists="replace")
    order_items.to_sql("order_items", conn, index=False, if_exists="replace")
    conn.executescript(
        """
        CREATE INDEX idx_orders_timestamp ON orders(order_timestamp);
        CREATE INDEX idx_orders_city ON orders(city);
        CREATE INDEX idx_orders_customer ON orders(customer_id);
        CREATE INDEX idx_order_items_order ON order_items(order_id);
        CREATE INDEX idx_order_items_category ON order_items(category);
        """
    )
    return conn
