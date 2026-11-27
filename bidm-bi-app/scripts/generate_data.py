"""Generates the Egypt Retail sales dataset (simulated, Jan 2025 - Jun 2026).
Run:  python scripts/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
dates = pd.date_range("2025-01-01", "2026-06-30", freq="D")
branches = {"Cairo": 1.35, "Alexandria": 1.05, "Giza": 0.95, "New Capital": 0.85, "Mansoura": 0.70}
cats = {  # base daily revenue, base margin, marketing intensity
    "Electronics": (9000, 0.19, 0.060),
    "Home Appliances": (7000, 0.24, 0.050),
    "Groceries": (8500, 0.17, 0.020),
    "Fashion": (5000, 0.31, 0.080),
    "Beauty & Care": (3800, 0.41, 0.090),
}
channels = {"Store": 0.55, "Online": 0.30, "Mobile App": 0.15}

rows = []
for d in dates:
    season = 1 + 0.12 * np.sin((d.dayofyear / 365) * 2 * np.pi) + (0.25 if d.month in (3, 4, 12) else 0)
    weekend = 1.15 if d.weekday() in (4, 5) else 1.0
    growth = 1 + 0.14 * ((d - dates[0]).days / 365)  # ~14% growth per year
    for b, bw in branches.items():
        for c, (base, margin, mk) in cats.items():
            for ch, cw in channels.items():
                if rng.random() > 0.45:
                    continue
                rev = base * bw * cw * 2.2 * season * weekend * growth * rng.lognormal(0, 0.25)
                m = margin + rng.normal(0, 0.025) + (0.015 if ch == "Online" else 0)
                rating = np.clip(rng.normal(4.4, 0.35), 2.5, 5)
                # Built-in business story: Giza Electronics problems in Q1 2026
                if b == "Giza" and c == "Electronics" and pd.Timestamp("2026-01-01") <= d < pd.Timestamp("2026-04-01"):
                    m -= 0.045
                    rating = np.clip(rng.normal(3.62, 0.4), 2.5, 5)
                    rev *= 0.92
                profit = rev * m
                mkt = rev * mk * rng.uniform(0.7, 1.3)
                rows.append((d.date(), b, c, ch, round(rev, 2), round(rev - profit, 2), round(profit, 2),
                             int(max(1, rev / rng.uniform(250, 900))), round(mkt, 2), round(rating, 2)))

df = pd.DataFrame(rows, columns=["Date", "Branch", "Category", "Channel", "Revenue_EGP", "Cost_EGP",
                                 "Profit_EGP", "Units_Sold", "Marketing_Spend_EGP", "Customer_Rating"])
out = Path(__file__).parent.parent / "data" / "egypt_retail_sales.csv"
df.to_csv(out, index=False)
print(df.shape, f"{out.stat().st_size/1e6:.2f} MB")
