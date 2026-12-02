# Optional: Build a Power BI report from the same dataset

The Streamlit app is the code-based interactive dashboard. This guide lets you also create a genuine Power BI Desktop report from the included CSV files. Power BI Desktop is a separate manual step; this repository does not contain a `.pbix` file.

## 1. Import the CSV files

1. Open Power BI Desktop.
2. Select **Get data → Text/CSV** and import `data/orders.csv`.
3. Repeat for `data/order_items.csv`.
4. In Power Query, check data types:
   - `orders[order_timestamp]`: Date/Time
   - `orders[delivery_minutes]`: Whole number (blank for cancelled orders)
   - monetary columns in both tables: Decimal number
   - `order_items[quantity]`: Whole number
5. Select **Close & Apply**.

## 2. Create the relationship

In Model view, create this one-to-many relationship:

- `orders[order_id]` (one) → `order_items[order_id]` (many)
- Cross-filter direction: Single
- Relationship: Active

Use fields from the `orders` table for order-level metrics. Use `order_items` for product/category analysis. Avoid summing order totals after joining to line items, because an order with multiple lines would be counted more than once.

## 3. Add DAX measures

Create these measures in the `orders` table:

```dax
Orders Placed = COUNTROWS(orders)

Delivered Orders =
CALCULATE(
    COUNTROWS(orders),
    orders[order_status] = "Delivered"
)

Cancelled Orders =
CALCULATE(
    COUNTROWS(orders),
    orders[order_status] = "Cancelled"
)

GMV =
CALCULATE(
    SUM(orders[order_total]),
    orders[order_status] = "Delivered"
)

Average Order Value =
DIVIDE([GMV], [Delivered Orders])

Cancellation Rate =
DIVIDE([Cancelled Orders], [Orders Placed])

Average Delivery Minutes =
CALCULATE(
    AVERAGE(orders[delivery_minutes]),
    orders[order_status] = "Delivered"
)

Unique Delivered Customers =
CALCULATE(
    DISTINCTCOUNT(orders[customer_id]),
    orders[order_status] = "Delivered"
)

Repeat Customers =
VAR CustomerOrderCounts =
    ADDCOLUMNS(
        VALUES(orders[customer_id]),
        "DeliveredCount",
            CALCULATE(
                COUNTROWS(orders),
                orders[order_status] = "Delivered"
            )
    )
RETURN
    COUNTROWS(FILTER(CustomerOrderCounts, [DeliveredCount] >= 2))

Repeat Customer Rate =
DIVIDE([Repeat Customers], [Unique Delivered Customers])

Units Sold = SUM(order_items[quantity])

Category Item Revenue = SUM(order_items[line_total])
```

Format `GMV`, `Average Order Value`, and `Category Item Revenue` as Indian Rupee (₹). Format cancellation and repeat customer rates as percentages.

## 4. Suggested report layout

- KPI cards: GMV, Orders Placed, AOV, Cancellation Rate, Average Delivery Minutes, Repeat Customer Rate
- Line chart: Date vs GMV
- Bar chart: City vs GMV
- Bar chart: Category vs Units Sold or Category Item Revenue
- Donut chart: Order Status vs Orders Placed
- Slicers: Order Date, City, Payment Method
- Table: City, Orders Placed, Delivered Orders, GMV, Average Delivery Minutes

## 5. Interpret the metrics carefully

- The dataset is synthetic and intended for portfolio demonstration only.
- GMV counts delivered orders only and includes order-level discount and delivery fee through `order_total`.
- Category Item Revenue is the sum of line-item values before order-level discounts and delivery fees. It will not necessarily equal GMV.
- The repeat-customer measure responds to the current report filter context. With a date slicer selected, it measures repeat customers within that selected period.

Save the Power BI report as `quick-commerce-analytics.pbix`. You can keep the `.pbix` in your own local project folder; the CSVs, SQL, Python app, and documentation are already suitable for GitHub.
