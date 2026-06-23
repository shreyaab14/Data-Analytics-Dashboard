"""Streamlit analytics dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.analytics import (
    calculate_kpis,
    cluster_customers,
    customer_retention,
    forecast_sales,
    segment_customers,
    top_products,
)
from src.data_loader import build_data_bundle
from src.visuals import (
    customer_segments_chart,
    forecast_chart,
    geography_chart,
    kpi_trend_chart,
    revenue_by_category,
    top_products_chart,
)


st.set_page_config(page_title="Data Analytics Dashboard", layout="wide")


@st.cache_data(show_spinner="Loading and preparing data...")
def load_bundle() -> object:
    data_dir = Path(__file__).parent / "data"
    return build_data_bundle(data_dir)


bundle = load_bundle()
orders = bundle.orders
customer_summary = segment_customers(bundle.customer_summary)
clustered_customers = cluster_customers(bundle.customer_summary)
product_summary = bundle.product_summary
time_summary = bundle.time_summary
kpis = calculate_kpis(orders)
retention = customer_retention(orders)
forecast_df = forecast_sales(time_summary)

st.title("Data Analytics Dashboard")
st.caption("Executive-style BI dashboard built with Python, Pandas, and Streamlit.")

sidebar = st.sidebar
sidebar.header("Filters")
date_range = sidebar.date_input(
    "Order date range",
    value=(orders["order_date"].min().date(), orders["order_date"].max().date()),
)
segments = sidebar.multiselect("Customer segments", sorted(orders["segment"].unique()), default=sorted(orders["segment"].unique()))
categories = sidebar.multiselect("Categories", sorted(orders["category"].unique()), default=sorted(orders["category"].unique()))
search_term = sidebar.text_input("Search customer or product")

filtered = orders.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[(filtered["order_date"].dt.date >= date_range[0]) & (filtered["order_date"].dt.date <= date_range[1])]
filtered = filtered[filtered["segment"].isin(segments)]
filtered = filtered[filtered["category"].isin(categories)]
if search_term:
    mask = filtered["customer_name"].str.contains(search_term, case=False, na=False) | filtered["product_name"].str.contains(search_term, case=False, na=False)
    filtered = filtered[mask]

filtered_kpis = calculate_kpis(filtered) if not filtered.empty else {k: 0 for k in kpis}

page = st.radio(
    "Dashboard Page",
    ["Executive Summary", "Sales Analysis", "Customer Analytics", "Product Analytics", "Business Insights"],
    horizontal=True,
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue", f"${filtered_kpis['total_revenue']:,.0f}")
col2.metric("Total Profit", f"${filtered_kpis['total_profit']:,.0f}")
col3.metric("AOV", f"${filtered_kpis['average_order_value']:,.2f}")
col4.metric("Retention", f"{retention:.1%}")

if page == "Executive Summary":
    st.plotly_chart(kpi_trend_chart(time_summary), use_container_width=True)
    c1, c2 = st.columns(2)
    c1.plotly_chart(revenue_by_category(filtered), use_container_width=True)
    c2.plotly_chart(customer_segments_chart(customer_summary), use_container_width=True)
    st.dataframe(top_products(product_summary), use_container_width=True)

elif page == "Sales Analysis":
    st.plotly_chart(kpi_trend_chart(time_summary), use_container_width=True)
    st.plotly_chart(revenue_by_category(filtered), use_container_width=True)
    st.plotly_chart(geography_chart(filtered), use_container_width=True)
    st.dataframe(
        time_summary.assign(sales_growth_pct=lambda d: (d["sales_growth"] * 100).round(2))[
            ["order_month", "total_revenue", "sales_growth_pct"]
        ]
    )

elif page == "Customer Analytics":
    st.plotly_chart(customer_segments_chart(customer_summary), use_container_width=True)
    st.dataframe(customer_summary.sort_values("total_revenue", ascending=False).head(20), use_container_width=True)
    st.subheader("Customer Clusters")
    st.dataframe(clustered_customers[["customer_name", "segment", "cluster", "total_revenue", "recency_days"]].head(20), use_container_width=True)

elif page == "Product Analytics":
    st.plotly_chart(top_products_chart(product_summary), use_container_width=True)
    st.dataframe(top_products(product_summary, 15), use_container_width=True)

else:
    st.subheader("Actionable Business Insights")
    insights = [
        "Focus retention campaigns on repeat buyers because repeat purchasing directly lifts revenue stability.",
        "Protect high-revenue categories with stock and pricing review because they carry most of the income concentration.",
        "Use low-profit products for bundle offers because they can improve basket size without heavy margin pressure.",
        "Track monthly sales growth and investigate dips early because trend breakdowns often precede quarter-end misses.",
    ]
    for item in insights:
        st.write(f"- {item}")
    st.plotly_chart(forecast_chart(forecast_df), use_container_width=True)
