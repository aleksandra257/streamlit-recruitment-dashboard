"""
Interactive recruitment KPI dashboard.

Same kind of KPI story as the Power BI dashboards on the resume
(pipeline funnel, source effectiveness, recruiter performance, budget)
built on an open-source stack anyone can open in a browser without a
Power BI license: Streamlit + pandas + Plotly.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).parent / "data" / "recruitment_data.csv"

st.set_page_config(page_title="Recruitment KPI Dashboard", layout="wide")


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["applied_date"])
    df["hire_date"] = pd.to_datetime(df["hire_date"], errors="coerce")
    df["applied_month"] = df["applied_date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data()

# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
st.sidebar.header("Filters")

departments = st.sidebar.multiselect(
    "Department", sorted(df["department"].unique()), default=sorted(df["department"].unique())
)
sources = st.sidebar.multiselect(
    "Source", sorted(df["source"].unique()), default=sorted(df["source"].unique())
)
date_min, date_max = df["applied_date"].min().date(), df["applied_date"].max().date()
date_range = st.sidebar.date_input("Applied date range", (date_min, date_max), min_value=date_min, max_value=date_max)

start_date, end_date = (date_range if isinstance(date_range, tuple) and len(date_range) == 2
                         else (date_min, date_max))

mask = (
    df["department"].isin(departments)
    & df["source"].isin(sources)
    & (df["applied_date"].dt.date >= start_date)
    & (df["applied_date"].dt.date <= end_date)
)
filtered = df[mask]

# ---------------------------------------------------------------------------
# Header + KPI row
# ---------------------------------------------------------------------------
st.title("Recruitment KPI Dashboard")
st.caption("Synthetic data - see data/generate_data.py")

total_applications = len(filtered)
total_hires = int(filtered["hired"].sum())
hire_rate = (100 * total_hires / total_applications) if total_applications else 0
avg_days_to_hire = filtered.loc[filtered["hired"], "days_to_hire"].mean()
total_cost = filtered.loc[filtered["hired"], "cost_of_hire"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Applications", f"{total_applications:,}")
k2.metric("Hires", f"{total_hires:,}")
k3.metric("Hire Rate", f"{hire_rate:.1f}%")
k4.metric("Avg Days to Hire", f"{avg_days_to_hire:.0f}" if pd.notna(avg_days_to_hire) else "-")
k5.metric("Total Hiring Cost", f"${total_cost:,.0f}")

st.divider()

# ---------------------------------------------------------------------------
# Funnel + trend
# ---------------------------------------------------------------------------
col1, col2 = st.columns([1, 1.3])

with col1:
    st.subheader("Hiring Funnel")
    funnel_counts = [
        len(filtered),
        int(filtered["reached_screening"].sum()),
        int(filtered["reached_interview"].sum()),
        int(filtered["reached_offer"].sum()),
        int(filtered["hired"].sum()),
    ]
    funnel_df = pd.DataFrame({
        "stage": ["Applied", "Screening", "Interview", "Offer", "Hired"],
        "count": funnel_counts,
    })
    fig_funnel = px.funnel(funnel_df, x="count", y="stage")
    st.plotly_chart(fig_funnel, use_container_width=True)

with col2:
    st.subheader("Applications & Hires Over Time")
    monthly = (
        filtered.groupby("applied_month")
        .agg(applications=("application_id", "count"), hires=("hired", "sum"))
        .reset_index()
    )
    fig_trend = px.line(monthly, x="applied_month", y=["applications", "hires"], markers=True)
    fig_trend.update_layout(legend_title_text="", xaxis_title="", yaxis_title="Count")
    st.plotly_chart(fig_trend, use_container_width=True)

# ---------------------------------------------------------------------------
# Source effectiveness + department breakdown
# ---------------------------------------------------------------------------
col3, col4 = st.columns(2)

with col3:
    st.subheader("Source Effectiveness")
    by_source = (
        filtered.groupby("source")
        .agg(applications=("application_id", "count"), hires=("hired", "sum"))
        .assign(hire_rate_pct=lambda d: (100 * d["hires"] / d["applications"]).round(1))
        .reset_index()
        .sort_values("hire_rate_pct", ascending=False)
    )
    fig_source = px.bar(by_source, x="source", y="hire_rate_pct", text="hire_rate_pct")
    fig_source.update_traces(texttemplate="%{text}%", textposition="outside")
    fig_source.update_layout(yaxis_title="Hire rate (%)", xaxis_title="")
    st.plotly_chart(fig_source, use_container_width=True)

with col4:
    st.subheader("Hires by Department")
    by_dept = (
        filtered.groupby("department")["hired"].sum().reset_index().sort_values("hired", ascending=False)
    )
    fig_dept = px.bar(by_dept, x="department", y="hired")
    fig_dept.update_layout(yaxis_title="Hires", xaxis_title="")
    st.plotly_chart(fig_dept, use_container_width=True)

# ---------------------------------------------------------------------------
# Recruiter leaderboard + raw data
# ---------------------------------------------------------------------------
st.subheader("Recruiter Leaderboard")
leaderboard = (
    filtered.groupby("recruiter")
    .agg(applications=("application_id", "count"), hires=("hired", "sum"),
         avg_days_to_hire=("days_to_hire", "mean"))
    .assign(hire_rate_pct=lambda d: (100 * d["hires"] / d["applications"]).round(1))
    .reset_index()
    .sort_values("hires", ascending=False)
)
leaderboard["avg_days_to_hire"] = leaderboard["avg_days_to_hire"].round(1)
st.dataframe(leaderboard, use_container_width=True, hide_index=True)

with st.expander("Show filtered raw data"):
    st.dataframe(filtered, use_container_width=True, hide_index=True)
