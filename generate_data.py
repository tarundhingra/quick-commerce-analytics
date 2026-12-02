"""Generate a reproducible synthetic quick-commerce dataset for the dashboard.

The generated records are simulated and do not represent a real company or customers.
Run: python generate_data.py
"""
from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)

SEED = 42
N_ORDERS = 6000
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 11, 30, 23, 59, 59)

CITIES = {
    "Bengaluru": ["BLR-01", "BLR-02", "BLR-03"],
    "Delhi": ["DEL-01", "DEL-02", "DEL-03"],
    "Hyderabad": ["HYD-01", "HYD-02"],
    "Mumbai": ["MUM-01", "MUM-02", "MUM-03"],
    "Pune": ["PUN-01", "PUN-02"],
    "Chandigarh": ["CHD-01", "CHD-02"],
    "Jaipur": ["JAI-01", "JAI-02"],
}

PRODUCTS = {
    "Groceries": [("Atta 5kg", 250, 340), ("Rice 5kg", 280, 420), ("Cooking Oil 1L", 115, 180), ("Dal 1kg", 110, 190)],
    "Snacks & Beverages": [("Potato Chips", 20, 50), ("Cold Coffee", 45, 95), ("Fruit Juice", 55, 120), ("Cookies", 30, 90)],
    "Dairy & Bakery": [("Milk 1L", 55, 75), ("Bread", 35, 65), ("Curd 400g", 35, 60), ("Cheese Slices", 90, 150)],
    "Personal Care": [("Shampoo", 120, 280), ("Toothpaste", 55, 130), ("Soap Pack", 60, 120), ("Face Wash", 100, 240)],
    "Fruits & Vegetables": [("Banana 1 Dozen", 45, 80), ("Apples 1kg", 120, 220), ("Tomato 1kg", 25, 70), ("Onion 1kg", 25, 65)],
    "Household": [("Detergent", 90, 220), ("Dishwash Liquid", 75, 160), ("Tissue Pack", 45, 110), ("Garbage Bags", 60, 130)],
}
CATEGORY_WEIGHTS = [0.28, 0.23, 0.18, 0.12, 0.12, 0.07]
CATEGORIES = list(PRODUCTS)


def random_timestamp(rng: random.Random) -> datetime:
    seconds = int((END_DATE - START_DATE).total_seconds())
    ts = START_DATE + timedelta(seconds=rng.randint(0, seconds))
    # Quick-commerce order volumes tend to be busier around meal/evening hours.
    hour = rng.choices([8, 10, 12, 14, 17, 19, 21, 23], weights=[8, 8, 15, 8, 15, 22, 16, 8])[0]
    return ts.replace(hour=hour, minute=rng.randint(0, 59), second=rng.randint(0, 59))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rng = random.Random(SEED)
    customers = [f"CUS-{i:05d}" for i in range(1, 2501)]
    orders: list[dict] = []
    items: list[dict] = []

    for index in range(1, N_ORDERS + 1):
        order_id = f"QK-{index:06d}"
        timestamp = random_timestamp(rng)
        city = rng.choice(list(CITIES))
        store_id = rng.choice(CITIES[city])
        customer_id = rng.choices(customers, weights=[3 if i < 700 else 1 for i in range(len(customers))], k=1)[0]
        status = rng.choices(["Delivered", "Cancelled"], weights=[0.935, 0.065])[0]
        payment = rng.choices(["UPI", "Card", "Wallet", "Cash"], weights=[0.58, 0.20, 0.14, 0.08])[0]

        line_items = []
        number_of_items = rng.choices([1, 2, 3, 4, 5], weights=[0.18, 0.30, 0.27, 0.17, 0.08])[0]
        for line_no in range(1, number_of_items + 1):
            category = rng.choices(CATEGORIES, weights=CATEGORY_WEIGHTS, k=1)[0]
            product_name, low, high = rng.choice(PRODUCTS[category])
            unit_price = round(rng.uniform(low, high), 2)
            quantity = rng.choices([1, 2, 3, 4], weights=[0.70, 0.22, 0.06, 0.02])[0]
            line_total = round(unit_price * quantity, 2)
            line_items.append({
                "order_id": order_id,
                "line_id": f"{order_id}-L{line_no}",
                "product_name": product_name,
                "category": category,
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total,
            })

        subtotal = round(sum(item["line_total"] for item in line_items), 2)
        discount_rate = rng.choices([0.0, 0.05, 0.10, 0.15], weights=[0.48, 0.30, 0.17, 0.05])[0]
        discount_amount = round(subtotal * discount_rate, 2)
        delivery_fee = 0.0 if subtotal >= 499 or rng.random() < 0.25 else 19.0
        order_total = round(subtotal - discount_amount + delivery_fee, 2)
        city_delay = {"Bengaluru": 2, "Delhi": 3, "Hyderabad": 1, "Mumbai": 4, "Pune": 1, "Chandigarh": 0, "Jaipur": 1}[city]
        delivery_minutes = ""
        if status == "Delivered":
            delivery_minutes = max(8, min(50, round(rng.gauss(19 + city_delay, 5))))

        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "city": city,
            "dark_store_id": store_id,
            "order_status": status,
            "payment_method": payment,
            "delivery_minutes": delivery_minutes,
            "subtotal": subtotal,
            "discount_amount": discount_amount,
            "delivery_fee": delivery_fee,
            "order_total": order_total,
        })
        items.extend(line_items)

    write_csv(DATA_DIR / "orders.csv", list(orders[0]), orders)
    write_csv(DATA_DIR / "order_items.csv", list(items[0]), items)
    print(f"Generated {len(orders):,} orders and {len(items):,} order-item rows in {DATA_DIR}")


if __name__ == "__main__":
    main()
