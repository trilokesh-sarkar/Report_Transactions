import os

import pandas as pd
import streamlit as st

from utils.auth import require_password
from utils.budget_config import MONTHLY_BUDGET
from utils.filter_state import persistent_multiselect, reset_filter_button
from utils.github_storage import read_csv


def fmt_currency(value: float) -> str:
    return f"INR {value:,.0f}"


@st.cache_data(ttl=3600, show_spinner=False)
def calculate_month_summary(
    source: pd.DataFrame, selected_month: str, monthly_budget: float
):
    """Cache monthly KPIs and chart tables by transaction filters and month."""
    data = source.copy()
    data["period"] = pd.to_datetime(data["period"], errors="coerce")
    data["amount"] = pd.to_numeric(data["amount"], errors="coerce").fillna(0.0)
    data = data.dropna(subset=["period"])
    data["year_month"] = data["period"].dt.to_period("M").astype(str)

    current_month = data[data["year_month"] == selected_month].copy()
    if current_month.empty:
        return None

    selected_start = pd.Period(selected_month, freq="M").start_time
    previous_month = (pd.Period(selected_month, freq="M") - 1).strftime("%Y-%m")
    previous_spend = float(data.loc[data["year_month"] == previous_month, "amount"].sum())
    current_spend = float(current_month["amount"].sum())
    previous_exists = bool((data["year_month"] == previous_month).any())
    mom_change = (
        (current_spend - previous_spend) / previous_spend * 100
        if previous_exists and previous_spend > 0 else None
    )

    category_summary = (
        current_month.groupby("category")["amount"]
        .agg(Total_Spend="sum", Transactions="size", Average_Transaction="mean")
        .sort_values("Total_Spend", ascending=False)
    )
    category_summary["Share_%"] = (
        category_summary["Total_Spend"] / current_spend * 100 if current_spend else 0.0
    )
    category_summary = category_summary.reset_index().rename(columns={"category": "Category"})

    daily_summary = (
        current_month.assign(day=current_month["period"].dt.normalize())
        .groupby("day")["amount"].sum().sort_index()
    )
    month_end = selected_start + pd.offsets.MonthEnd(0)
    monthly_trend = (
        data[data["period"] <= month_end]
        .groupby("year_month")["amount"].sum().sort_index().tail(12)
    )

    summary = {
        "month": selected_month,
        "total_spend": current_spend,
        "previous_spend": previous_spend if previous_exists else None,
        "mom_change": mom_change,
        "transaction_count": int(len(current_month)),
        "average_transaction": float(current_month["amount"].mean()),
        "active_day_average": current_spend / max(daily_summary.size, 1),
        "active_days": int(daily_summary.size),
        "top_category": str(category_summary.iloc[0]["Category"]),
        "top_category_spend": float(category_summary.iloc[0]["Total_Spend"]),
        "top_category_share": float(category_summary.iloc[0]["Share_%"]),
        "highest_spend_day": daily_summary.idxmax(),
        "highest_spend_day_total": float(daily_summary.max()),
        "budget_used_pct": current_spend / monthly_budget * 100,
        "budget_remaining": monthly_budget - current_spend,
    }
    return summary, category_summary, daily_summary, monthly_trend


st.set_page_config(page_title="Monthly Spend Summary", layout="wide")
require_password()

css_path = ".streamlit/styles.css"
if os.path.exists(css_path):
    with open(css_path, encoding="utf-8") as css_file:
        st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)

st.title("Monthly Spend Summary")
st.caption("A focused view of monthly spending, changes, categories, and daily activity.")

df = read_csv().copy()
df["period"] = pd.to_datetime(df["period"], errors="coerce")
df["year_month"] = df["period"].dt.to_period("M").astype(str)
df = df.dropna(subset=["period", "year_month"])

st.sidebar.markdown("### Monthly Summary Filters")
filter_col1, filter_col2 = st.sidebar.columns(2)
with filter_col1:
    selected_years = persistent_multiselect(
        "Year", sorted(df["year"].dropna().unique(), reverse=True), "years"
    )
    selected_accounts = persistent_multiselect(
        "Account", sorted(df["accounts"].dropna().unique()), "accounts"
    )
with filter_col2:
    include_categories = persistent_multiselect(
        "Include category", sorted(df["category"].dropna().unique()),
        "include_categories", placeholder="All categories",
    )
    exclude_categories = persistent_multiselect(
        "Exclude category", sorted(df["category"].dropna().unique()),
        "exclude_categories", placeholder="None",
    )

reset_filter_button()

comparison_source = df.copy()
if selected_accounts:
    comparison_source = comparison_source[comparison_source["accounts"].isin(selected_accounts)]
if include_categories:
    comparison_source = comparison_source[comparison_source["category"].isin(include_categories)]
if exclude_categories:
    comparison_source = comparison_source[~comparison_source["category"].isin(exclude_categories)]

visible_months_source = comparison_source.copy()
if selected_years:
    visible_months_source = visible_months_source[visible_months_source["year"].isin(selected_years)]

month_options = sorted(visible_months_source["year_month"].dropna().unique(), reverse=True)
if not month_options:
    st.warning("No data available after applying these filters.")
    st.stop()

selected_month = st.sidebar.selectbox(
    "Summary month", month_options, index=0,
    format_func=lambda month: pd.Period(month, freq="M").strftime("%B %Y"),
)

cached_summary = calculate_month_summary(comparison_source, selected_month, MONTHLY_BUDGET)
if cached_summary is None:
    st.warning("No transactions found for the selected month.")
    st.stop()

summary, category_summary, daily_summary, monthly_trend = cached_summary
st.subheader(pd.Period(selected_month, freq="M").strftime("%B %Y"))

metric_cols = st.columns(4)
metric_cols[0].metric("Monthly spend", fmt_currency(summary["total_spend"]))
if summary["mom_change"] is None:
    metric_cols[1].metric("Change vs previous month", "N/A")
else:
    metric_cols[1].metric(
        "Change vs previous month",
        f"{summary['mom_change']:+.1f}%",
        delta=(
            f"{summary['total_spend'] - summary['previous_spend']:+,.0f} INR vs previous month"
        ),
        delta_color="inverse",
    )
metric_cols[2].metric("Transactions", f"{summary['transaction_count']:,}")
metric_cols[3].metric("Average transaction", fmt_currency(summary["average_transaction"]))

metric_cols = st.columns(4)
metric_cols[0].metric("Average per active day", fmt_currency(summary["active_day_average"]))
metric_cols[1].metric("Days with spending", summary["active_days"])
metric_cols[2].metric(
    "Top category", summary["top_category"],
    f"{fmt_currency(summary['top_category_spend'])} · {summary['top_category_share']:.1f}%",
)
metric_cols[3].metric(
    "Highest spend day", summary["highest_spend_day"].strftime("%d %b"),
    fmt_currency(summary["highest_spend_day_total"]),
)

budget_col1, budget_col2 = st.columns([3, 1])
with budget_col1:
    st.markdown("#### Monthly budget progress")
    st.progress(min(max(summary["budget_used_pct"] / 100, 0.0), 1.0))
    st.caption(
        f"{summary['budget_used_pct']:.1f}% of {fmt_currency(MONTHLY_BUDGET)} used"
    )
with budget_col2:
    st.metric("Budget remaining", fmt_currency(summary["budget_remaining"]))

st.markdown("### Spend trend")
trend_frame = monthly_trend.rename_axis("Month").to_frame("Spend")
trend_frame.index = pd.to_datetime(trend_frame.index)
st.line_chart(trend_frame, height=280)

st.markdown("### Category breakdown")
category_col, table_col = st.columns([1, 1.4])
with category_col:
    category_chart = category_summary.head(10).set_index("Category")[["Total_Spend"]]
    st.bar_chart(category_chart, height=320)
with table_col:
    category_display = category_summary.rename(
        columns={
            "Total_Spend": "Spend",
            "Transactions": "Transactions",
            "Average_Transaction": "Avg transaction",
            "Share_%": "Share %",
        }
    ).copy()
    category_display["Spend"] = category_display["Spend"].map(fmt_currency)
    category_display["Avg transaction"] = category_display["Avg transaction"].map(fmt_currency)
    category_display["Share %"] = category_display["Share %"].map(lambda value: f"{value:.1f}%")
    st.dataframe(category_display, use_container_width=True, hide_index=True)

if st.toggle("Show daily spend details", value=False, key="monthly_daily_details"):
    st.markdown("### Daily spending")
    st.bar_chart(daily_summary.rename("Spend"), height=280)
    daily_table = daily_summary.rename("Spend").reset_index()
    daily_table["Spend"] = daily_table["Spend"].map(fmt_currency)
    daily_table["day"] = daily_table["day"].dt.strftime("%d %b %Y")
    st.dataframe(daily_table.rename(columns={"day": "Date"}), use_container_width=True, hide_index=True)
