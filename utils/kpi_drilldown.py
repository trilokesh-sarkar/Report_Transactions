import streamlit as st
import pandas as pd
import altair as alt
from utils.github_storage import _kpi_cache_key


@st.cache_data(ttl=3600, show_spinner=False)
def calculate_chart_tables(source, persisted_cache=None):
    """Build chart data once for each unchanged filtered transaction set."""
    if persisted_cache is not None and not persisted_cache.empty:
        matching = persisted_cache[persisted_cache["cache_key"].astype(str) == _kpi_cache_key(source)]
        if not matching.empty:
            def view(name):
                rows = matching[matching["view"] == name].copy()
                return rows

            monthly = view("monthly").rename(columns={"dimension_1": "year_month"})
            monthly["year_month"] = pd.to_datetime(monthly["year_month"])
            category_monthly = view("category_monthly").rename(
                columns={"dimension_1": "year_month", "dimension_2": "category"}
            )
            category_monthly["year_month"] = pd.to_datetime(category_monthly["year_month"])
            category_share = view("category_share").rename(columns={"dimension_1": "category"})
            category_share["percent"] = (category_share["amount"] / category_share["amount"].sum() * 100).round(1)
            daily = view("daily").rename(columns={"dimension_1": "period"})
            daily["period"] = pd.to_datetime(daily["period"])
            weekly = view("weekly").rename(columns={"dimension_1": "year_week"})
            month_weekday = view("seasonal_month").rename(columns={"dimension_1": "m"})
            month_weekday["m"] = pd.to_numeric(month_weekday["m"], errors="coerce")
            calendar = view("calendar").rename(
                columns={"dimension_1": "date", "dimension_2": "month", "dimension_3": "day"}
            )
            calendar["date"] = pd.to_datetime(calendar["date"]).dt.date
            calendar["day"] = pd.to_numeric(calendar["day"], errors="coerce")
            calendar["year"] = pd.to_datetime(calendar["date"]).dt.year
            return {"monthly": monthly, "category_monthly": category_monthly,
                    "category_share": category_share, "daily": daily, "weekly": weekly,
                    "month_weekday": month_weekday, "calendar": calendar}

    source = source.copy()
    source["period"] = pd.to_datetime(source["period"], errors="coerce")
    source["amount"] = pd.to_numeric(source["amount"], errors="coerce").fillna(0.0)
    source = source.dropna(subset=["period"])
    source["year_month"] = source["period"].dt.to_period("M").astype(str)
    source["year_week"] = source["period"].dt.strftime("%G-W%V")

    monthly = source.groupby("year_month")["amount"].sum().reset_index()
    monthly["year_month"] = pd.to_datetime(monthly["year_month"])
    monthly = monthly.sort_values("year_month")
    category_monthly = source.groupby(["year_month", "category"])["amount"].sum().reset_index()
    category_monthly["year_month"] = pd.to_datetime(category_monthly["year_month"])
    category_share = source.groupby("category")["amount"].sum().reset_index()
    category_share["percent"] = (category_share["amount"] / category_share["amount"].sum() * 100).round(1)
    daily = source.groupby("period")["amount"].sum().reset_index()
    weekly = source.groupby("year_week")["amount"].sum().reset_index()
    month_weekday = source.assign(m=source["period"].dt.month).groupby("m")["amount"].sum().reset_index()
    calendar = source.assign(date=source["period"].dt.date).groupby("date")["amount"].sum().reset_index()
    calendar["year"] = pd.to_datetime(calendar["date"]).dt.year
    calendar["month"] = pd.to_datetime(calendar["date"]).dt.strftime("%b")
    calendar["day"] = pd.to_datetime(calendar["date"]).dt.day

    return {"monthly": monthly, "category_monthly": category_monthly,
            "category_share": category_share, "daily": daily, "weekly": weekly,
            "month_weekday": month_weekday, "calendar": calendar}

# ===============================================================
# 🔥 MAIN KPI RENDER FUNCTION (CALL FROM app.py)
# ===============================================================
def render_kpi_suite(filtered, get_income, persisted_cache=None, cache_loader=None):
    """Render one selected analysis to keep first load and mobile views light."""
    st.subheader("KPI Drilldown Suite")
    analysis_options = [
        "Select an analysis...",
        "Monthly spend trend",
        "Month-on-month comparison",
        "Rolling 3-month spend",
        "Category trend timeline",
        "Income, expense, and savings",
        "Net savings trend",
        "Category spend share",
        "Best and worst month",
        "Expense stability",
        "Survival estimate",
        "Cumulative spending",
        "Transaction outliers",
        "Seasonal monthly spend",
        "Daily spend trend",
        "Weekly spend trend",
        "Daily spend calendar",
    ]
    selected_analysis = st.selectbox(
        "Choose an analysis",
        analysis_options,
        key="kpi_analysis_selector",
    )
    if selected_analysis == analysis_options[0]:
        st.caption("Choose an analysis to load its chart. Other charts stay unloaded until selected.")
        return

    if persisted_cache is None and cache_loader is not None:
        persisted_cache = cache_loader()

    source = filtered.copy()
    chart_tables = calculate_chart_tables(source, persisted_cache)
    monthly = chart_tables["monthly"].copy()
    if monthly.empty:
        st.info("No monthly data is available for this filter selection.")
        return
    monthly["income"] = [get_income(month) for month in monthly["year_month"]]
    monthly["savings"] = monthly["income"] - monthly["amount"]

    if selected_analysis == "Monthly spend trend":
        base = alt.Chart(monthly).encode(x="year_month:T", y="amount:Q")
        chart = base.mark_line(point=True, color="#29B6F6") + base.mark_text(
            dy=-12, fontSize=12, color="yellow", fontWeight="bold"
        ).encode(text="amount:Q")
        st.altair_chart(chart, use_container_width=True)

    elif selected_analysis == "Month-on-month comparison":
        base = alt.Chart(monthly).encode(x="year_month:T", y="amount:Q")
        chart = base.mark_bar(size=38, color="#26D67D") + base.mark_text(
            dy=-10, fontSize=12, fontWeight="bold", color="white"
        ).encode(text="amount:Q")
        st.altair_chart(chart, use_container_width=True)

    elif selected_analysis == "Rolling 3-month spend":
        monthly["roll"] = monthly["amount"].rolling(3).mean()
        st.altair_chart(
            alt.Chart(monthly).mark_line(point=True, color="#FFC107").encode(
                x="year_month:T", y="roll:Q"
            ),
            use_container_width=True,
        )

    elif selected_analysis == "Category trend timeline":
        cat = chart_tables["category_monthly"]
        line = alt.Chart(cat).mark_line(point=True).encode(
            x="year_month:T",
            y=alt.Y("amount:Q", scale=alt.Scale(type="log")),
            color="category:N",
        )
        labels = alt.Chart(cat).mark_text(dy=-10, fontSize=10).encode(
            x="year_month:T", y="amount:Q", text="amount:Q", color="category:N"
        )
        st.altair_chart(line + labels, use_container_width=True)

    elif selected_analysis == "Income, expense, and savings":
        melt = monthly.melt("year_month", value_vars=["amount", "income", "savings"])
        line = alt.Chart(melt).mark_line(point=True).encode(
            x="year_month:T", y="value:Q", color="variable:N"
        )
        labels = alt.Chart(melt).mark_text(dy=-10, fontSize=10).encode(
            x="year_month:T", y="value:Q", text="value:Q", color="variable:N"
        )
        st.altair_chart(line + labels, use_container_width=True)

    elif selected_analysis == "Net savings trend":
        area = alt.Chart(monthly).mark_area(color="#00C853", opacity=0.5).encode(
            x="year_month:T", y="savings:Q"
        )
        labels = alt.Chart(monthly).mark_text(dy=-10, fontSize=11, color="white").encode(
            x="year_month:T", y="savings:Q", text="savings:Q"
        )
        st.altair_chart(area + labels, use_container_width=True)

    elif selected_analysis == "Category spend share":
        share = chart_tables["category_share"]
        bars = alt.Chart(share).mark_bar(color="#FFCA28").encode(
            x="category:N", y="percent:Q"
        )
        labels = alt.Chart(share).mark_text(dy=-8, fontSize=11, fontWeight="bold").encode(
            x="category:N", y="percent:Q", text="percent:Q"
        )
        st.altair_chart(bars + labels, use_container_width=True)

    elif selected_analysis == "Best and worst month":
        best = monthly.loc[monthly["amount"].idxmax()]
        worst = monthly.loc[monthly["amount"].idxmin()]
        left, right = st.columns(2)
        left.metric("Highest-spend month", best["year_month"].strftime("%b %Y"), f"INR {best['amount']:,.0f}")
        right.metric("Lowest-spend month", worst["year_month"].strftime("%b %Y"), f"INR {worst['amount']:,.0f}")

    elif selected_analysis == "Expense stability":
        if len(monthly) > 2:
            volatility = monthly["amount"].pct_change().abs().mean() * 100
            st.metric("Stability score", f"{max(0, 100 - volatility):.1f}%")
            st.caption("Higher scores mean monthly spending is more consistent.")
        else:
            st.info("Need at least 3 months of data.")

    elif selected_analysis == "Survival estimate":
        burn = monthly["amount"].mean()
        surplus = monthly["income"].sum() - monthly["amount"].sum()
        if burn > 0:
            st.metric("Estimated months covered", f"{surplus / burn:.1f}")
        else:
            st.info("Not enough data to estimate.")

    elif selected_analysis == "Cumulative spending":
        monthly["cumulative"] = monthly["amount"].cumsum()
        st.altair_chart(
            alt.Chart(monthly).mark_line(point=True).encode(
                x="year_month:T", y="cumulative:Q"
            ),
            use_container_width=True,
        )

    elif selected_analysis == "Transaction outliers":
        st.altair_chart(
            alt.Chart(source).mark_boxplot(color="#8E44AD").encode(
                x="category:N", y="amount:Q"
            ),
            use_container_width=True,
        )

    elif selected_analysis == "Seasonal monthly spend":
        month_sum = chart_tables["month_weekday"]
        bars = alt.Chart(month_sum).mark_bar(color="#5DADE2").encode(x="m:N", y="amount:Q")
        labels = alt.Chart(month_sum).mark_text(dy=-10, fontSize=11).encode(
            x="m:N", y="amount:Q", text="amount:Q"
        )
        st.altair_chart(bars + labels, use_container_width=True)

    elif selected_analysis == "Daily spend trend":
        daily = chart_tables["daily"]
        line = alt.Chart(daily).mark_line(color="#FFA500", strokeWidth=2).encode(
            x="period:T", y="amount:Q"
        )
        dots = alt.Chart(daily).mark_circle(size=65, color="#FFC300").encode(
            x="period:T", y="amount:Q"
        )
        labels = alt.Chart(daily).mark_text(dy=-12, fontSize=10, fontWeight="bold", color="white").encode(
            x="period:T", y="amount:Q", text="amount:Q"
        )
        st.altair_chart(line + dots + labels, use_container_width=True)
        st.caption(
            f"Highest day: INR {daily.amount.max():,.0f} | Average: INR {daily.amount.mean():,.0f} | "
            f"Lowest: INR {daily.amount.min():,.0f}"
        )

    elif selected_analysis == "Weekly spend trend":
        weekly = chart_tables["weekly"]
        strip = alt.Chart(weekly).mark_line(color="#00E5FF", strokeWidth=2.4).encode(
            x="year_week:N", y="amount:Q"
        )
        dots = alt.Chart(weekly).mark_circle(size=50, color="#00FFFF").encode(
            x="year_week:N", y="amount:Q"
        )
        labels = alt.Chart(weekly).mark_text(dy=-12, fontSize=10, fontWeight="bold", color="white").encode(
            x="year_week:N", y="amount:Q", text="amount:Q"
        )
        st.altair_chart(strip + dots + labels, use_container_width=True)
        st.caption(
            f"Highest week: INR {weekly.amount.max():,.0f} | Average: INR {weekly.amount.mean():,.0f} | "
            f"Lowest: INR {weekly.amount.min():,.0f}"
        )

    elif selected_analysis == "Daily spend calendar":
        calendar = chart_tables["calendar"]
        heat = alt.Chart(calendar).mark_rect().encode(
            x=alt.X("day:O", title="Day"),
            y=alt.Y("month:O", title="Month"),
            color=alt.Color("amount:Q", scale=alt.Scale(scheme="yellowgreenblue"),
                            legend=alt.Legend(title="Daily spend (INR)")),
            tooltip=["date", "amount"],
        ).properties(height=320)
        labels = alt.Chart(calendar).mark_text(
            color="white", fontSize=11, fontWeight="bold", dy=-2
        ).encode(x="day:O", y="month:O", text="amount:Q")
        st.altair_chart(heat + labels, use_container_width=True)
        st.caption(
            f"Highest day: INR {calendar.amount.max():,.0f} | Average: INR {calendar.amount.mean():,.0f} | "
            f"Lowest: INR {calendar.amount.min():,.0f}"
        )
