# E-Commerce Order Performance & Customer Retention Analysis

This project analyzes 1,800 e-commerce orders (July 2025 – June 2026) to understand revenue drivers, return patterns, delivery bottlenecks, and discount effectiveness.

## Project Structure

- `data/customer_orders.csv` — Order-level dataset (1,800 records)
- `analyze.py` — Data generation, metric aggregation, and chart creation
- `build_report.py` — Builds the formatted Word report (`Analytics_Report_Ecommerce_Retention.docx`)
- `charts/` — Generated PNG visualizations used in the report

## How to Run

```bash
pip install pandas matplotlib seaborn python-docx
python analyze.py
python build_report.py
```

## Key Findings

- **Total Net Revenue:** INR 3,921,778.04 across 1,800 orders (AOV: INR 2,178.77)
- **Category Split:** Electronics leads revenue, while Apparel has the highest return rate
- **Delivery Impact:** East region averages ~4.8 days vs. ~3.0 days in West; orders taking 5+ days show higher return rates
- **Discounts:** 20%–30% discount tiers reduce net AOV and correlate with higher returns
