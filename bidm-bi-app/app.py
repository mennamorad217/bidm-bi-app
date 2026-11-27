"""Executive BI Dashboard - Egypt Retail 2025-2026
Streamlit + Plotly | BIDM Assignment 3
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ------------------------------------------------------------------ config
st.set_page_config(page_title="Egypt Retail Executive BI", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "egypt_retail_sales.csv"  # relative path = cloud-safe
MARGIN_TARGET = 24.0   # % target
CSAT_TARGET = 4.0      # rating target
TEMPLATE = "plotly_dark"


# ------------------------------------------------------------------ data
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Date"])
    df["YearMonth"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    return df


def kpis(d: pd.DataFrame) -> dict:
    rev, prof = d["Revenue_EGP"].sum(), d["Profit_EGP"].sum()
    return {
        "revenue": rev,
        "profit": prof,
        "margin": prof / rev * 100 if rev else 0.0,
        "orders": d["Units_Sold"].sum(),
        "rating": d["Customer_Rating"].mean() if len(d) else 0.0,
    }


def pct_delta(cur: float, prev: float):
    return None if not prev else f"{(cur / prev - 1) * 100:+.1f}% YoY"


df = load_data()

# ------------------------------------------------------------------ sidebar filters (OLAP slice / dice)
st.sidebar.title("🎛️ Filters")
min_d, max_d = df["Date"].min().date(), df["Date"].max().date()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
branches = st.sidebar.multiselect("Branch", sorted(df["Branch"].unique()), default=sorted(df["Branch"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
channels = st.sidebar.multiselect("Channel", sorted(df["Channel"].unique()), default=sorted(df["Channel"].unique()))

if not (isinstance(date_range, tuple) and len(date_range) == 2):
    st.info("Please pick both a start and an end date.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

dim_mask = df["Branch"].isin(branches) & df["Category"].isin(categories) & df["Channel"].isin(channels)
filtered = df[dim_mask & df["Date"].between(start, end)]

# guard against empty filters
if filtered.empty:
    st.warning("⚠️ No data matches the current filters. Please widen your selection.")
    st.stop()

# previous-year comparison window (same filters, dates shifted -1 year)
prev = df[dim_mask & df["Date"].between(start - pd.DateOffset(years=1), end - pd.DateOffset(years=1))]

# ------------------------------------------------------------------ header + KPIs
st.title("📊 Egypt Retail — Executive BI Dashboard")
st.caption(f"{start:%d %b %Y} → {end:%d %b %Y}  |  {len(filtered):,} transactions  |  Source: data/egypt_retail_sales.csv")

cur, old = kpis(filtered), kpis(prev) if not prev.empty else None
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", f"EGP {cur['revenue']/1e6:.2f}M", pct_delta(cur["revenue"], old["revenue"]) if old else None)
c2.metric("Net Profit", f"EGP {cur['profit']/1e6:.2f}M", pct_delta(cur["profit"], old["profit"]) if old else None)
c3.metric("Profit Margin", f"{cur['margin']:.1f}%", f"{cur['margin'] - MARGIN_TARGET:+.1f} pts vs {MARGIN_TARGET:.0f}% target")
c4.metric("Units Sold", f"{cur['orders']:,.0f}", pct_delta(cur["orders"], old["orders"]) if old else None)
c5.metric("Customer Rating", f"{cur['rating']:.2f} / 5", f"{cur['rating'] - CSAT_TARGET:+.2f} vs {CSAT_TARGET:.1f} target")

# ------------------------------------------------------------------ automated insights
st.subheader("💡 Automated Insights")
bc = filtered.groupby(["Branch", "Category"]).agg(Rev=("Revenue_EGP", "sum"), Prof=("Profit_EGP", "sum"),
                                                 Rating=("Customer_Rating", "mean")).reset_index()
bc["Margin"] = bc["Prof"] / bc["Rev"] * 100
alerts = bc[(bc["Rating"] < CSAT_TARGET) | ((bc["Margin"] < 15) & (bc["Category"] != "Groceries"))]
if cur["margin"] < MARGIN_TARGET:
    st.warning(f"⚠️ Blended margin is {cur['margin']:.1f}%, below the {MARGIN_TARGET:.0f}% target.")
else:
    st.success(f"✅ Blended margin {cur['margin']:.1f}% meets the {MARGIN_TARGET:.0f}% target.")
for _, r in alerts.sort_values("Rating").head(3).iterrows():
    st.error(f"🚨 Action needed: **{r['Branch']} — {r['Category']}** has rating {r['Rating']:.2f}/5 "
             f"at {r['Margin']:.1f}% margin. Investigate fulfillment & warranty quality.")
top = filtered.groupby("Branch")["Revenue_EGP"].sum().sort_values(ascending=False)
st.info(f"🏆 Top performer: **{top.index[0]}** leads with EGP {top.iloc[0]/1e6:.2f}M "
        f"({top.iloc[0] / top.sum() * 100:.1f}% of revenue).")

# ------------------------------------------------------------------ visuals
tab1, tab2, tab3, tab4 = st.tabs(["📈 Trend", "📊 Comparison", "🎯 ROI & Drill-down", "🏆 Scorecard & Data"])

with tab1:
    monthly = filtered.groupby("YearMonth", as_index=False).agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    monthly["Margin_Pct"] = monthly["Profit"] / monthly["Revenue"] * 100
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["YearMonth"], y=monthly["Revenue"], name="Revenue (EGP)", marker_color="#3B82F6"), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["YearMonth"], y=monthly["Margin_Pct"], name="Margin %", mode="lines+markers",
                             line=dict(color="#10B981", width=3)), secondary_y=True)
    fig.add_hline(y=MARGIN_TARGET, line_dash="dot", line_color="#F59E0B", secondary_y=True, annotation_text="Target")
    fig.update_layout(title="Monthly Revenue vs Profit Margin %", hovermode="x unified", template=TEMPLATE, legend=dict(orientation="h"))
    fig.update_yaxes(title_text="Revenue (EGP)", secondary_y=False)
    fig.update_yaxes(title_text="Margin %", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    cat = filtered.groupby("Category", as_index=False).agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    cat["Margin"] = cat["Profit"] / cat["Revenue"] * 100
    cat = cat.sort_values("Revenue")
    fig = px.bar(cat, x="Revenue", y="Category", orientation="h", color="Margin", color_continuous_scale="Tealgrn",
                 text_auto=".3s", template=TEMPLATE, title="Revenue by Category (colored by Margin %)")
    st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        ch = filtered.groupby("Channel", as_index=False)["Revenue_EGP"].sum()
        fig = px.pie(ch, names="Channel", values="Revenue_EGP", hole=0.5, template=TEMPLATE, title="Channel Mix")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.box(filtered.assign(Margin=filtered["Profit_EGP"] / filtered["Revenue_EGP"] * 100),
                     x="Branch", y="Margin", color="Branch", template=TEMPLATE, title="Margin % Spread by Branch")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    roi = filtered.groupby(["Branch", "Category", "YearMonth"], as_index=False).agg(
        Marketing=("Marketing_Spend_EGP", "sum"), Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"))
    fig = px.scatter(roi, x="Marketing", y="Revenue", size="Profit", color="Category", hover_name="Branch",
                     template=TEMPLATE, title="Marketing Spend vs Revenue (bubble = Profit)",
                     labels={"Marketing": "Marketing Spend (EGP)", "Revenue": "Revenue (EGP)"})
    if len(roi) > 2:  # OLS trendline via numpy (no extra dependency)
        slope, intercept = np.polyfit(roi["Marketing"], roi["Revenue"], 1)
        r2 = np.corrcoef(roi["Marketing"], roi["Revenue"])[0, 1] ** 2
        xs = np.linspace(roi["Marketing"].min(), roi["Marketing"].max(), 50)
        fig.add_trace(go.Scatter(x=xs, y=slope * xs + intercept, mode="lines", name=f"OLS trend (R²={r2:.2f})",
                                 line=dict(color="white", dash="dash")))
    st.plotly_chart(fig, use_container_width=True)

    sun = filtered.groupby(["Branch", "Category", "Channel"], as_index=False)["Revenue_EGP"].sum()
    fig = px.sunburst(sun, path=["Branch", "Category", "Channel"], values="Revenue_EGP", template=TEMPLATE,
                      title="Drill-down: Branch → Category → Channel (click to drill)")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown("#### Branch Scorecard")
    sc = filtered.groupby("Branch").agg(Revenue=("Revenue_EGP", "sum"), Profit=("Profit_EGP", "sum"),
                                        Avg_Rating=("Customer_Rating", "mean")).reset_index()
    sc["Margin"] = sc["Profit"] / sc["Revenue"] * 100
    sc["Revenue"] = sc["Revenue"] / 1e6
    last6 = (filtered.groupby(["Branch", "YearMonth"])["Revenue_EGP"].sum().div(1e6).groupby("Branch")
             .apply(lambda s: s.tolist()[-6:]))
    sc["Monthly_Trend"] = sc["Branch"].map(last6)
    sc = sc.sort_values("Revenue", ascending=False)
    st.dataframe(
        sc[["Branch", "Revenue", "Margin", "Avg_Rating", "Monthly_Trend"]],
        use_container_width=True, hide_index=True,
        column_config={
            "Revenue": st.column_config.ProgressColumn("Revenue (EGP M)", format="%.1f", min_value=0,
                                                       max_value=float(sc["Revenue"].max())),
            "Margin": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
            "Avg_Rating": st.column_config.NumberColumn("CSAT", format="⭐ %.2f"),
            "Monthly_Trend": st.column_config.LineChartColumn("6-Mo Trend"),
        },
    )
    st.download_button("⬇️ Download filtered data (CSV)", filtered.drop(columns="YearMonth").to_csv(index=False).encode("utf-8"),
                       file_name="filtered_egypt_retail.csv", mime="text/csv")
    with st.expander("Preview filtered rows"):
        st.dataframe(filtered.drop(columns="YearMonth").head(200), use_container_width=True, hide_index=True)
