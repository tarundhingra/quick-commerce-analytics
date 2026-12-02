-- 1. Daily GMV and order trend
SELECT
    DATE(order_timestamp) AS order_date,
    COUNT(*) AS orders_placed,
    SUM(CASE WHEN order_status = 'Delivered' THEN order_total ELSE 0 END) AS gmv
FROM orders
GROUP BY DATE(order_timestamp)
ORDER BY order_date;

-- 2. City-level operating performance
SELECT
    city,
    COUNT(*) AS orders_placed,
    SUM(CASE WHEN order_status = 'Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
    ROUND(SUM(CASE WHEN order_status = 'Delivered' THEN order_total ELSE 0 END), 2) AS gmv,
    ROUND(AVG(CASE WHEN order_status = 'Delivered' THEN CAST(delivery_minutes AS REAL) END), 1) AS avg_delivery_minutes
FROM orders
GROUP BY city
ORDER BY gmv DESC;

-- 3. Category-level units and item revenue (join between order headers and line items)
SELECT
    i.category,
    SUM(i.quantity) AS units_sold,
    ROUND(SUM(i.line_total), 2) AS item_revenue,
    COUNT(DISTINCT o.order_id) AS orders_with_category
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
WHERE o.order_status = 'Delivered'
GROUP BY i.category
ORDER BY item_revenue DESC;

-- 4. Repeat customer rate using a CTE
WITH customer_orders AS (
    SELECT customer_id, COUNT(*) AS delivered_order_count
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS unique_customers,
    SUM(CASE WHEN delivered_order_count >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN delivered_order_count >= 2 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS repeat_customer_rate_pct
FROM customer_orders;

-- 5. Seven-day rolling GMV using a window function
WITH daily_gmv AS (
    SELECT
        DATE(order_timestamp) AS order_date,
        SUM(CASE WHEN order_status = 'Delivered' THEN order_total ELSE 0 END) AS gmv
    FROM orders
    GROUP BY DATE(order_timestamp)
)
SELECT
    order_date,
    gmv,
    ROUND(AVG(gmv) OVER (
        ORDER BY order_date
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ), 2) AS rolling_7_day_avg_gmv
FROM daily_gmv
ORDER BY order_date;
