from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from src.database import get_connection
from src.queries import (
    get_category_performance,
    get_city_performance,
    get_daily_trend,
    get_delivery_times,
    get_orders_preview,
    get_overview,
    get_payment_mix,
    get_status_mix,
)

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="Quick Commerce Analytics",
    page_icon="🛵",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner="Preparing the SQL database...")
def load_connection() -> sqlite3.Connection:
    return get_connection()


def format_inr(value: float) -> str:
    return f"₹{value:,.0f}"


def format_pct(value: float) -> str:
    return f"{value:.1f}%"


def format_minutes(value: float) -> str:
    return f"{value:.1f} min"


st.title("🛵 Quick Commerce Analytics Dashboard")
st.caption("An end-to-end SQL + Python analytics project using simulated quick-commerce order data.")

conn = load_connection()

with st.sidebar:
    st.header("Dashboard filters")
    min_date, max_date = conn.execute(
        "SELECT MIN(date(order_timestamp)), MAX(date(order_timestamp)) FROM orders"
    ).fetchone()
    min_date = date.fromisoformat(min_date)
    max_date = date.fromisoformat(max_date)
    selected_range = st.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="YYYY-MM-DD",
    )
    city_options = [row[0] for row in conn.execute("SELECT DISTINCT city FROM orders ORDER BY city").fetchall()]
    selected_cities = st.multiselect("City", city_options, default=city_options)
    st.divider()
    st.markdown("**Data source**")
    st.caption("Synthetic demonstration dataset. No real customer or company data is used.")
    st.download_button(
        "Download orders CSV",
        data=(ROOT / "data" / "orders.csv").read_bytes(),
        file_name="quick_commerce_orders.csv",
        mime="text/csv",
        use_container_width=True,
    )

if isinstance(selected_range, tuple):
    if len(selected_range) == 2:
        start_date, end_date = selected_range
    elif len(selected_range) == 1:
        start_date = end_date = selected_range[0]
    else:
        start_date = end_date = min_date
else:
    start_date = end_date = selected_range

if not selected_cities:
    st.warning("Select at least one city in the sidebar to view the dashboard.")
    st.stop()

metrics = get_overview(conn, start_date, end_date, selected_cities)

st.subheader("Business performance")
kpi_cols = st.columns(4)
kpi_cols[0].metric("GMV", format_inr(metrics["gmv"]), help="Delivered order value after discounts and including delivery fees.")
kpi_cols[1].metric("Orders placed", f"{metrics['total_orders']:,}", help="All orders created in the selected period, including cancellations.")
kpi_cols[2].metric("Average order value", format_inr(metrics["aov"]), help="GMV divided by delivered orders.")
kpi_cols[3].metric("Cancellation rate", format_pct(metrics["cancellation_rate"]), help="Cancelled orders divided by all orders placed.")

kpi_cols_2 = st.columns(4)
kpi_cols_2[0].metric("Delivered orders", f"{metrics['delivered_orders']:,}")
kpi_cols_2[1].metric("Avg. delivery time", format_minutes(metrics["avg_delivery"]))
kpi_cols_2[2].metric("Unique customers", f"{metrics['customers']:,}")
kpi_cols_2[3].metric("Repeat customer rate", format_pct(metrics["repeat_customer_rate"]), help="Customers with 2+ delivered orders divided by customers with at least 1 delivered order in the selected period.")

st.divider()

trend = get_daily_trend(conn, start_date, end_date, selected_cities)
category = get_category_performance(conn, start_date, end_date, selected_cities)
city = get_city_performance(conn, start_date, end_date, selected_cities)
status = get_status_mix(conn, start_date, end_date, selected_cities)
payment = get_payment_mix(conn, start_date, end_date, selected_cities)
delivery = get_delivery_times(conn, start_date, end_date, selected_cities)

left, right = st.columns(2)
with left:
    st.subheader("GMV trend")
    if not trend.empty:
        fig = px.line(trend, x="order_date", y="gmv", markers=True, labels={"order_date": "Order date", "gmv": "GMV (₹)"})
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), yaxis_tickprefix="₹", yaxis_tickformat=",.0f")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No records for the selected filters.")

with right:
    st.subheader("Revenue by product category")
    if not category.empty:
        fig = px.bar(category.sort_values("item_revenue"), x="item_revenue", y="category", orientation="h", text_auto=".2s", labels={"item_revenue": "Item revenue (₹)", "category": "Category"})
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), xaxis_tickprefix="₹", xaxis_tickformat=",.0f")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No delivered item records for the selected filters.")

left, right = st.columns(2)
with left:
    st.subheader("City performance")
    if not city.empty:
        fig = px.bar(city, x="city", y="gmv", color="avg_delivery_minutes", text_auto=".2s", labels={"city": "City", "gmv": "GMV (₹)", "avg_delivery_minutes": "Avg. delivery (min)"}, color_continuous_scale="Blues")
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), yaxis_tickprefix="₹", yaxis_tickformat=",.0f")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No city records for the selected filters.")

with right:
    st.subheader("Order status mix")
    if not status.empty:
        fig = px.pie(status, names="order_status", values="order_count", hole=0.55)
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), legend_title_text="Status")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No order records for the selected filters.")

left, right = st.columns(2)
with left:
    st.subheader("Delivery time distribution")
    if not delivery.empty:
        fig = px.histogram(delivery, x="delivery_minutes", nbins=20, labels={"delivery_minutes": "Delivery time (minutes)"})
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), yaxis_title="Delivered orders")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No delivered orders for the selected filters.")

with right:
    st.subheader("Payment method mix")
    if not payment.empty:
        fig = px.bar(payment, x="payment_method", y="order_count", text_auto=True, labels={"payment_method": "Payment method", "order_count": "Orders"})
        fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No payment records for the selected filters.")

st.divider()
with st.expander("View SQL-backed order sample (latest 100 rows)"):
    preview = get_orders_preview(conn, start_date, end_date, selected_cities)
    st.dataframe(preview, use_container_width=True, hide_index=True)
    st.caption("The table is queried from the SQLite `orders` table using the currently selected date and city filters.")

with st.expander("Metric definitions and assumptions"):
    st.markdown(
        """
        - **GMV:** Sum of `order_total` for delivered orders. `order_total = subtotal - discount_amount + delivery_fee`.
        - **Average order value (AOV):** GMV divided by delivered orders.
        - **Cancellation rate:** Cancelled orders divided by all orders placed.
        - **Average delivery time:** Mean delivery minutes for delivered orders only.
        - **Repeat customer rate:** Customers with at least two delivered orders divided by customers with at least one delivered order in the selected period.
        - **Category revenue:** Sum of item line totals for delivered orders; excludes order-level discounts and delivery fees so category revenue will not necessarily equal GMV.
        - **Data limitation:** All records are synthetic and intended only for demonstrating analytics workflows. They are not market benchmarks.
        """
    )

st.caption("Built with Python · SQLite · SQL · Pandas · Plotly · Streamlit")
