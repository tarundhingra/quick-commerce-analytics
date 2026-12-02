"""Lightweight smoke test for data loading and core SQL calculations."""
from datetime import date

from src.database import get_connection
from src.queries import get_category_performance, get_overview


def main() -> None:
    conn = get_connection()
    cities = [row[0] for row in conn.execute("SELECT DISTINCT city FROM orders").fetchall()]
    overview = get_overview(conn, date(2026, 1, 1), date(2026, 11, 30), cities)
    categories = get_category_performance(conn, date(2026, 1, 1), date(2026, 11, 30), cities)

    assert overview["total_orders"] == 6000, overview
    assert overview["delivered_orders"] > 0
    assert 0 <= overview["cancellation_rate"] <= 100
    assert not categories.empty
    assert categories["category"].nunique() >= 5
    print("Smoke test passed.")
    print(overview)


if __name__ == "__main__":
    main()
