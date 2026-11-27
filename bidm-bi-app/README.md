# 📊 Egypt Retail — Executive BI Dashboard

Interactive Business Intelligence dashboard built with **Streamlit + Plotly** for the BIDM course (Assignment 3).
It turns ~18.5K retail transactions (Jan 2025 – Jun 2026, 5 branches, 5 categories, 3 channels) into live,
filterable KPIs, charts, automated alerts and a downloadable CSV.

🔗 **Live App:** `https://<your-app>.streamlit.app`  ← replace after deploying
📸 **Screenshot:** `docs/screenshot.png`  ← add a screenshot of your running app

## ✨ Features
| Area | What it does |
|---|---|
| **Sidebar filters (OLAP slice/dice)** | Date range, Branch, Category, Channel + empty-state guard |
| **KPI cards** | Revenue, Profit, Margin (vs 24% target), Units, Rating (vs 4.0 target), YoY deltas |
| **Plotly visuals** | Dual-axis trend, ranked category bar, channel donut, margin box plot, bubble scatter + OLS trendline, sunburst drill-down |
| **Insight engine** | Automatic warnings/alerts for margin & customer-rating problems |
| **Scorecard** | Branch table with progress bars + 6-month sparklines |
| **Export** | One-click filtered CSV download |

## 🗂️ Project Structure
```
├── app.py                    # Streamlit dashboard
├── requirements.txt          # Cloud dependencies
├── .gitignore                # Blocks .venv/, __pycache__/, .env
├── .streamlit/config.toml    # Dark executive theme
├── data/egypt_retail_sales.csv
└── scripts/generate_data.py  # Reproducible dataset generator
```

## 🚀 Run Locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows  (Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## 🧠 Key Insights
- **Revenue ≈ EGP 115.9M, blended margin ≈ 24.2%**; Cairo is the biggest branch (EGP 31.7M, ~27%).
- **Giza Electronics, Q1 2026:** margin fell to ~14.6% (vs ~19.5% normally) and rating to ~3.6/5, then recovered in Q2.
- **Beauty & Care** has the best margin (~41%) but the weakest marketing ROAS (~11x); **Groceries** has the highest ROAS (~50x) but the lowest margin (~17%).
- **Online** is the most profitable channel (25.2% margin) and already 30% of revenue.

## ✅ Business Recommendations
1. **Fix Giza Electronics fulfillment & warranty** — run a root-cause review; the Q1 2026 margin/rating drop shows a quality problem worth ~5 margin points.
2. **Reallocate marketing toward high-margin categories** — Beauty & Care and Fashion earn the best margins; test shifting budget from Groceries (already saturated, high ROAS but thin margin).
3. **Grow the Online channel** — highest margin and growing; invest in online-exclusive offers and the mobile app to lift share beyond 30%.

## 📝 Notes
Data is simulated for educational purposes (`scripts/generate_data.py`, seed 42).
