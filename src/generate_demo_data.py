# src/generate_demo_data.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)

n_days = 365
start_date = datetime.today() - timedelta(days=n_days-1)
dates = [start_date + timedelta(days=i) for i in range(n_days)]

products = [
    {"product_id": "P01", "name": "Sparkling Water", "cost": 0.2, "price": 1.0},
    {"product_id": "P02", "name": "Cola", "cost": 0.25, "price": 1.5},
    {"product_id": "P03", "name": "Iced Tea", "cost": 0.22, "price": 1.25},
    {"product_id": "P04", "name": "Energy Drink", "cost": 0.6, "price": 2.5},
    {"product_id": "P05", "name": "Juice", "cost": 0.3, "price": 1.8},
]

regions = ["North", "South", "East", "West"]
channels = ["Retail", "Wholesale", "Online"]

rows = []
for d in dates:
    for _ in range(np.random.poisson(8)):  # number of transactions per day
        prod = np.random.choice(products, p=[0.25, 0.3, 0.15, 0.15, 0.15])
        qty = np.random.randint(1, 50)
        region = np.random.choice(regions, p=[0.25,0.25,0.25,0.25])
        channel = np.random.choice(channels, p=[0.6,0.25,0.15])
        price = prod["price"] * (1 + np.random.normal(0, 0.02))  # small price noise
        discount = 0
        # random promotions
        if np.random.rand() < 0.03:
            discount = price * 0.1
        revenue = round(qty * (price - discount), 2)
        cost = round(qty * prod["cost"], 2)
        rows.append({
            "date": d.date(),
            "product_id": prod["product_id"],
            "product_name": prod["name"],
            "region": region,
            "channel": channel,
            "quantity": qty,
            "unit_price": round(price,2),
            "discount": round(discount,2),
            "revenue": revenue,
            "cost": cost,
        })

df = pd.DataFrame(rows)
os.makedirs("../data", exist_ok=True)
df.to_csv("../data/demo_sales.csv", index=False)
print("Wrote ../data/demo_sales.csv rows:", len(df))


