
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

folder = Path(__file__).resolve().parent

dashboard = pd.read_csv(folder / "dashboard_summary.csv")
experiment = pd.read_csv(folder / "experiment_summary.csv")
repeat = pd.read_csv(folder / "repeat_summary.csv")
city_repeat = pd.read_csv(folder / "city_repeat_summary.csv")
weekly = pd.read_csv(folder / "weekly_summary.csv")

st.title("🌙 Zippto – Night Owl Analysis")
st.caption("Business Performance and Free Delivery Experiment")

page = st.sidebar.radio(
    "Navigation",
    ["Night Owl Overview", "A/B Testing Analysis"]
)

if page == "Night Owl Overview":

    st.sidebar.header("Dashboard Filters")

    data = dashboard.copy()

    filters = {
        "city": "City",
        "hour_band": "Hour Band",
        "week_number": "Week",
        "order_period": "Order Period",
        "experiment_group": "Experiment Group"
    }

    for column, label in filters.items():
        options = sorted(dashboard[column].dropna().unique())
        selected = st.sidebar.multiselect(
            label, options, default=options
        )
        data = data[data[column].isin(selected)]
    if data.empty:
        st.warning("No data available for the selected filters.")
        st.stop()

    orders = data["total_orders"].sum()
    gmv = data["total_gmv"].sum()
    margin = data["total_margin"].sum()

    aov = gmv / orders if orders else 0
    margin_per_order = margin / orders if orders else 0
    on_time = (
        data["on_time_orders"].sum() / orders * 100
        if orders else 0
    )

    selected_cities = data["city"].unique()

    city_data_repeat = city_repeat[
        city_repeat["city"].isin(selected_cities)
    ]

    total_customers = city_data_repeat["total_customers"].sum()

    repeat_rate = (
        city_data_repeat["repeat_customers"].sum()
        / total_customers * 100
        if total_customers else 0
    )
    c1, c2, c3 = st.columns(3)

    c1.metric("Total Orders", f"{orders:,}")
    c2.metric("Total GMV", f"₹{gmv:,.0f}")
    c3.metric("Average Order Value", f"₹{aov:,.2f}")

    c4, c5, c6 = st.columns(3)

    c4.metric("Margin per Order", f"₹{margin_per_order:,.2f}")
    c5.metric("City-wise Repeat Rate", f"{repeat_rate:.2f}%")
    c6.metric("On-Time Delivery", f"{on_time:.2f}%")

    st.caption("Repeat rate reflects cities only, across all weeks and order periods.")

    st.divider()

    left, right = st.columns(2)

    city_data = data.groupby("city", as_index=False)[
        "total_orders"
    ].sum()

    left.plotly_chart(
        px.bar(
            city_data, x="city", y="total_orders",
            color="city", title="Orders by City"
        ),
        use_container_width=True
    )

    period_data = data.groupby("order_period", as_index=False)[
        "total_orders"
    ].sum()

    right.plotly_chart(
        px.pie(
            period_data, names="order_period",
            values="total_orders", hole=0.4,
            title="Day vs Night Orders"
        ),
        use_container_width=True
    )

    trend = data.groupby(
        ["week_number", "order_period"],
        as_index=False
    )["total_orders"].sum()

    st.plotly_chart(
        px.line(
            trend, x="week_number", y="total_orders",
            color="order_period", markers=True,
            title="Weekly Order Trend"
        ),
        use_container_width=True
    )

    st.subheader("City to Hour Band Drill-Down")

    city = st.selectbox(
        "Select City",
        ["All Cities"] + sorted(data["city"].unique())
    )

    detail = data.copy()

    if city != "All Cities":
        detail = detail[detail["city"] == city]

    detail = detail.groupby(
        "hour_band", as_index=False
    )[["total_orders", "total_margin"]].sum()

    detail["margin_per_order"] = (
        detail["total_margin"] / detail["total_orders"]
    )

    st.plotly_chart(
        px.bar(
            detail, x="hour_band",
            y="margin_per_order",
            color="hour_band",
            title="Contribution Margin by Hour Band"
        ),
        use_container_width=True
    )

else:

    st.header("Free Delivery Experiment")

    groups = st.sidebar.multiselect(
        "Experiment Group",
        experiment["experiment_group"].tolist(),
        default=experiment["experiment_group"].tolist()
    )

    exp = experiment[
        experiment["experiment_group"].isin(groups)
    ]
    
    if exp.empty:
        st.warning("Please select an experiment group.")
        st.stop()
    assigned = exp["assigned_users"].sum()
    converted = exp["converted_users"].sum()
    orders = exp["total_night_orders"].sum()
    margin = exp["total_margin"].sum()

    c1, c2, c3 = st.columns(3)

    c1.metric("Assigned Users", f"{assigned:,}")
    c2.metric(
        "Conversion Rate",
        f"{converted / assigned * 100 if assigned else 0:.2f}%"
    )
    c3.metric(
        "Orders per User",
        f"{orders / assigned if assigned else 0:.4f}"
    )

    c4, c5, c6 = st.columns(3)

    c4.metric(
        "Margin per User",
        f"₹{margin / assigned if assigned else 0:.2f}"
    )
    c5.metric(
        "Margin per Order",
        f"₹{margin / orders if orders else 0:.2f}"
    )
    aov = exp["total_gmv"].sum() / orders if orders else 0

    c6.metric("Average Order Value", f"₹{aov:,.2f}")

    left, right = st.columns(2)

    left.plotly_chart(
        px.bar(
            exp, x="experiment_group",
            y="orders_per_user",
            color="experiment_group",
            title="Night Orders per Assigned User"
        ),
        use_container_width=True
    )

    right.plotly_chart(
        px.bar(
            exp, x="experiment_group",
            y="margin_per_user",
            color="experiment_group",
            title="Margin per Assigned User"
        ),
        use_container_width=True
    )

    trend = weekly[
        weekly["experiment_group"].isin(groups)
    ]

    st.plotly_chart(
        px.line(
            trend, x="week_number",
            y="orders_per_user",
            color="experiment_group",
            markers=True,
            title="Weekly Experiment Trend"
        ),
        use_container_width=True
    )

    st.subheader("Overall Experiment Findings")

    st.write("Night order frequency increased by 14.85%.")
    st.write("Contribution margin per user declined by ₹19.17.")
    st.write("The promotional impact declined over time.")

    st.subheader("Business Recommendation")

    st.write(
        "Avoid a full free-delivery rollout. "
        "Test targeted offers and minimum order value conditions."
    )

st.divider()
st.caption("Developed by Sakshee Shree | Data Analyst Project")
