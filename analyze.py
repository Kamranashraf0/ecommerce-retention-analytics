import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set reproducible seed
np.random.seed(42)
random.seed(42)

os.makedirs("data", exist_ok=True)
os.makedirs("charts", exist_ok=True)

# 1. Generate realistic e-commerce order data (1,800 orders over 12 months)
n_orders = 1800
start_date = datetime(2025, 7, 1)
dates = [start_date + timedelta(days=random.randint(0, 364)) for _ in range(n_orders)]
dates.sort()

regions = ["North", "South", "West", "East"]
region_weights = [0.30, 0.28, 0.25, 0.17]

categories = ["Electronics", "Apparel", "Home & Kitchen", "Beauty & Care", "Sports"]
cat_weights = [0.24, 0.28, 0.22, 0.16, 0.10]

payment_methods = ["UPI", "Credit Card", "Debit Card", "Cash on Delivery", "Net Banking"]
pay_weights = [0.42, 0.22, 0.14, 0.15, 0.07]

customer_pool = [f"CUST-{1000 + i}" for i in range(720)]

rows = []
for i in range(n_orders):
    order_id = f"ORD-{20250001 + i}"
    cust_id = random.choice(customer_pool)
    order_date = dates[i]
    region = random.choices(regions, weights=region_weights, k=1)[0]
    category = random.choices(categories, weights=cat_weights, k=1)[0]
    payment = random.choices(payment_methods, weights=pay_weights, k=1)[0]

    # Category-specific base price
    base_prices = {
        "Electronics": (4500, 1800),
        "Apparel": (1400, 550),
        "Home & Kitchen": (2200, 900),
        "Beauty & Care": (950, 380),
        "Sports": (1900, 750),
    }
    mean_p, std_p = base_prices[category]
    order_value = max(299.0, round(np.random.normal(mean_p, std_p), 2))

    # Seasonal bump in Oct-Nov (festive) and Jan
    if order_date.month in [10, 11]:
        order_value = round(order_value * np.random.uniform(1.08, 1.25), 2)

    discount_pct = random.choices([0, 5, 10, 15, 20, 30], weights=[0.32, 0.18, 0.22, 0.13, 0.10, 0.05], k=1)[0]
    net_value = round(order_value * (1 - discount_pct / 100.0), 2)

    # Delivery days depend on region
    region_delay = {"North": 3.2, "West": 3.0, "South": 3.5, "East": 4.8}
    delivery_days = max(1, int(round(np.random.normal(region_delay[region], 1.4))))

    # Return probability increases with Apparel, COD, high discount, and slow delivery
    ret_prob = 0.05
    if category == "Apparel":
        ret_prob += 0.09
    elif category == "Electronics":
        ret_prob += 0.04
    if payment == "Cash on Delivery":
        ret_prob += 0.06
    if discount_pct >= 20:
        ret_prob += 0.05
    if delivery_days >= 6:
        ret_prob += 0.06
    returned = 1 if random.random() < ret_prob else 0

    # Support ticket probability
    ticket_prob = 0.04 + (0.25 if returned else 0) + (0.08 if delivery_days >= 6 else 0)
    support_ticket = 1 if random.random() < ticket_prob else 0

    rows.append({
        "order_id": order_id,
        "customer_id": cust_id,
        "order_date": order_date.strftime("%Y-%m-%d"),
        "region": region,
        "category": category,
        "payment_method": payment,
        "gross_value": order_value,
        "discount_pct": discount_pct,
        "net_value": net_value,
        "delivery_days": delivery_days,
        "returned": returned,
        "support_ticket": support_ticket,
    })

df = pd.DataFrame(rows)
df.to_csv("data/customer_orders.csv", index=False)

# 2. Compute repeat customer flag based on customer order count
cust_counts = df["customer_id"].value_counts()
df["repeat_customer"] = df["customer_id"].map(lambda c: 1 if cust_counts[c] > 1 else 0)
df["order_date"] = pd.to_datetime(df["order_date"])
df["month"] = df["order_date"].dt.to_period("M").astype(str)

# Print summary metrics for verification
total_orders = len(df)
total_revenue = df["net_value"].sum()
aov = df["net_value"].mean()
return_rate = df["returned"].mean() * 100
repeat_rate = df["repeat_customer"].mean() * 100
avg_delivery = df["delivery_days"].mean()

print(f"Total Orders: {total_orders}")
print(f"Total Net Revenue: INR {total_revenue:,.2f}")
print(f"Average Order Value: INR {aov:,.2f}")
print(f"Overall Return Rate: {return_rate:.2f}%")
print(f"Repeat Order Share: {repeat_rate:.2f}%")
print(f"Average Delivery Time: {avg_delivery:.2f} days")

# 3. Generate Charts
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 150

# Chart 1: Monthly Revenue & Order Volume
monthly = df.groupby("month").agg(
    revenue=("net_value", "sum"),
    orders=("order_id", "count")
).reset_index()

fig, ax1 = plt.subplots(figsize=(9, 4.5))
ax1.bar(monthly["month"], monthly["revenue"] / 1000, color="#2b5c8f", alpha=0.85, label="Net Revenue (INR '000)")
ax1.set_ylabel("Net Revenue (INR '000)", color="#2b5c8f", fontweight="bold")
ax1.tick_params(axis="x", rotation=45)
ax1.set_title("Monthly Net Revenue and Order Volume (Jul 2025 - Jun 2026)", fontweight="bold", pad=12)

ax2 = ax1.twinx()
ax2.plot(monthly["month"], monthly["orders"], color="#d95f02", marker="o", linewidth=2, label="Order Count")
ax2.set_ylabel("Order Count", color="#d95f02", fontweight="bold")
ax2.grid(False)

fig.tight_layout()
plt.savefig("charts/monthly_revenue_orders.png")
plt.close()

# Chart 2: Category Revenue vs Return Rate
cat_stats = df.groupby("category").agg(
    revenue=("net_value", "sum"),
    return_rate=("returned", lambda x: x.mean() * 100)
).sort_values("revenue", ascending=False).reset_index()

fig, ax1 = plt.subplots(figsize=(8.5, 4.5))
bars = ax1.bar(cat_stats["category"], cat_stats["revenue"] / 1000, color="#3b7a57", alpha=0.85)
ax1.set_ylabel("Net Revenue (INR '000)", color="#3b7a57", fontweight="bold")
ax1.set_title("Category Performance: Net Revenue vs. Return Rate", fontweight="bold", pad=12)

ax2 = ax1.twinx()
ax2.plot(cat_stats["category"], cat_stats["return_rate"], color="#c0392b", marker="s", linewidth=2, linestyle="--")
ax2.set_ylabel("Return Rate (%)", color="#c0392b", fontweight="bold")
ax2.grid(False)

fig.tight_layout()
plt.savefig("charts/category_margin_returns.png")
plt.close()

# Chart 3: Delivery Time vs Repeat Purchase Rate
df["delivery_bucket"] = pd.cut(
    df["delivery_days"],
    bins=[0, 2, 4, 6, 20],
    labels=["1-2 Days", "3-4 Days", "5-6 Days", "7+ Days"]
)
deliv_stats = df.groupby("delivery_bucket", observed=False).agg(
    repeat_rate=("repeat_customer", lambda x: x.mean() * 100),
    return_rate=("returned", lambda x: x.mean() * 100)
).reset_index()

fig, ax = plt.subplots(figsize=(8, 4.2))
x = np.arange(len(deliv_stats))
w = 0.35
ax.bar(x - w/2, deliv_stats["repeat_rate"], width=w, label="Repeat Customer Share (%)", color="#2b5c8f")
ax.bar(x + w/2, deliv_stats["return_rate"], width=w, label="Return Rate (%)", color="#d95f02")
ax.set_xticks(x)
ax.set_xticklabels(deliv_stats["delivery_bucket"])
ax.set_ylabel("Percentage (%)")
ax.set_title("Impact of Delivery Speed on Repeat Orders and Returns", fontweight="bold", pad=12)
ax.legend()
fig.tight_layout()
plt.savefig("charts/delivery_vs_repeat.png")
plt.close()

# Chart 4: Discount Band Performance
disc_stats = df.groupby("discount_pct").agg(
    aov=("net_value", "mean"),
    return_rate=("returned", lambda x: x.mean() * 100)
).reset_index()

fig, ax1 = plt.subplots(figsize=(8, 4.2))
ax1.bar(disc_stats["discount_pct"].astype(str) + "%", disc_stats["aov"], color="#5c6bc0", alpha=0.85)
ax1.set_ylabel("Average Order Value (INR)", color="#5c6bc0", fontweight="bold")
ax1.set_xlabel("Discount Tier")
ax1.set_title("Discount Tier vs. Average Order Value & Return Rate", fontweight="bold", pad=12)

ax2 = ax1.twinx()
ax2.plot(disc_stats["discount_pct"].astype(str) + "%", disc_stats["return_rate"], color="#e53935", marker="o", linewidth=2)
ax2.set_ylabel("Return Rate (%)", color="#e53935", fontweight="bold")
ax2.grid(False)

fig.tight_layout()
plt.savefig("charts/discount_band_performance.png")
plt.close()

print("Charts generated successfully.")
