from __future__ import annotations

import sqlite3
from datetime import date

import pandas as pd


def _where_clause(start_date: date, end_date: date, cities: list[str]) -> tuple[str, list]:
    if not cities:
        raise ValueError("Select at least one city.")
    city_placeholders = ",".join("?" for _ in cities)
    where = f"date(o.order_timestamp) BETWEEN ? AND ? AND o.city IN ({city_placeholders})"
    return where, [start_date.isoformat(), end_date.isoformat(), *cities]


def get_overview(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> dict:
    where, params = _where_clause(start_date, end_date, cities)
    row = conn.execute(
        f"""
        SELECT
            COUNT(*) AS total_orders,
            SUM(CASE WHEN o.order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
            SUM(CASE WHEN o.order_status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled_orders,
            SUM(CASE WHEN o.order_status = 'Delivered' THEN o.order_total ELSE 0 END) AS gmv,
            AVG(CASE WHEN o.order_status = 'Delivered' THEN o.order_total END) AS aov,
            AVG(CASE WHEN o.order_status = 'Delivered' THEN CAST(o.delivery_minutes AS REAL) END) AS avg_delivery,
            COUNT(DISTINCT CASE WHEN o.order_status = 'Delivered' THEN o.customer_id END) AS customers
        FROM orders o
        WHERE {where}
        """,
        params,
    ).fetchone()

    repeat_row = conn.execute(
        f"""
        WITH customer_orders AS (
            SELECT o.customer_id, COUNT(*) AS delivered_order_count
            FROM orders o
            WHERE {where} AND o.order_status = 'Delivered'
            GROUP BY o.customer_id
        )
        SELECT
            COUNT(*) AS unique_customers,
            SUM(CASE WHEN delivered_order_count >= 2 THEN 1 ELSE 0 END) AS repeat_customers
        FROM customer_orders
        """,
        params,
    ).fetchone()

    total = row[0] or 0
    cancelled = row[2] or 0
    unique_customers = repeat_row[0] or 0
    repeat_customers = repeat_row[1] or 0
    return {
        "total_orders": total,
        "delivered_orders": row[1] or 0,
        "cancelled_orders": cancelled,
        "gmv": row[3] or 0.0,
        "aov": row[4] or 0.0,
        "avg_delivery": row[5] or 0.0,
        "customers": row[6] or 0,
        "cancellation_rate": (cancelled / total * 100) if total else 0.0,
        "repeat_customer_rate": (repeat_customers / unique_customers * 100) if unique_customers else 0.0,
    }


def get_daily_trend(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT
            date(o.order_timestamp) AS order_date,
            COUNT(*) AS orders_placed,
            SUM(CASE WHEN o.order_status = 'Delivered' THEN o.order_total ELSE 0 END) AS gmv
        FROM orders o
        WHERE {where}
        GROUP BY date(o.order_timestamp)
        ORDER BY order_date
        """,
        conn,
        params=params,
    )


def get_category_performance(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT
            i.category,
            SUM(i.quantity) AS units_sold,
            ROUND(SUM(i.line_total), 2) AS item_revenue,
            COUNT(DISTINCT o.order_id) AS orders_with_category
        FROM orders o
        JOIN order_items i ON o.order_id = i.order_id
        WHERE {where} AND o.order_status = 'Delivered'
        GROUP BY i.category
        ORDER BY item_revenue DESC
        """,
        conn,
        params=params,
    )


def get_city_performance(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT
            o.city,
            COUNT(*) AS orders_placed,
            SUM(CASE WHEN o.order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
            ROUND(SUM(CASE WHEN o.order_status = 'Delivered' THEN o.order_total ELSE 0 END), 2) AS gmv,
            ROUND(AVG(CASE WHEN o.order_status = 'Delivered' THEN CAST(o.delivery_minutes AS REAL) END), 1) AS avg_delivery_minutes
        FROM orders o
        WHERE {where}
        GROUP BY o.city
        ORDER BY gmv DESC
        """,
        conn,
        params=params,
    )


def get_status_mix(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT o.order_status, COUNT(*) AS order_count
        FROM orders o
        WHERE {where}
        GROUP BY o.order_status
        ORDER BY order_count DESC
        """,
        conn,
        params=params,
    )


def get_payment_mix(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT o.payment_method, COUNT(*) AS order_count
        FROM orders o
        WHERE {where}
        GROUP BY o.payment_method
        ORDER BY order_count DESC
        """,
        conn,
        params=params,
    )


def get_delivery_times(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT CAST(o.delivery_minutes AS INTEGER) AS delivery_minutes
        FROM orders o
        WHERE {where} AND o.order_status = 'Delivered'
          AND o.delivery_minutes IS NOT NULL
        """,
        conn,
        params=params,
    )


def get_orders_preview(conn: sqlite3.Connection, start_date: date, end_date: date, cities: list[str]) -> pd.DataFrame:
    where, params = _where_clause(start_date, end_date, cities)
    return pd.read_sql_query(
        f"""
        SELECT order_id, order_timestamp, city, dark_store_id, customer_id,
               order_status, payment_method, delivery_minutes, order_total
        FROM orders o
        WHERE {where}
        ORDER BY order_timestamp DESC
        LIMIT 100
        """,
        conn,
        params=params,
    )
