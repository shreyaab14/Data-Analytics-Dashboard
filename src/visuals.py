"""Plotly visualizations for the dashboard."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def kpi_trend_chart(time_summary: pd.DataFrame) -> go.Figure:
    fig = px.line(time_summary, x="order_month", y="total_revenue", title="Sales Trend Over Time")
    fig.update_layout(template="plotly_white", xaxis_title="", yaxis_title="Revenue")
    return fig


def revenue_by_category(orders: pd.DataFrame) -> go.Figure:
    agg = orders.groupby("category", as_index=False)["sales"].sum().sort_values("sales", ascending=False)
    fig = px.bar(agg, x="category", y="sales", title="Revenue by Category", color="category")
    fig.update_layout(template="plotly_white", showlegend=False)
    return fig


def customer_segments_chart(customer_summary: pd.DataFrame) -> go.Figure:
    agg = customer_summary.groupby("value_segment", as_index=False)["total_revenue"].sum()
    fig = px.pie(agg, names="value_segment", values="total_revenue", title="Customer Value Segments")
    fig.update_layout(template="plotly_white")
    return fig


def top_products_chart(product_summary: pd.DataFrame) -> go.Figure:
    top = product_summary.head(10)
    fig = px.bar(top, x="total_revenue", y="product_name", orientation="h", title="Top Performing Products")
    fig.update_layout(template="plotly_white", yaxis_title="")
    return fig


def geography_chart(orders: pd.DataFrame) -> go.Figure:
    if "state" not in orders.columns:
        return go.Figure()
    agg = orders.groupby("state", as_index=False)["sales"].sum().sort_values("sales", ascending=False).head(20)
    fig = px.bar(agg, x="state", y="sales", title="Top States by Revenue")
    fig.update_layout(template="plotly_white", xaxis_tickangle=-45)
    return fig


def forecast_chart(forecast_df: pd.DataFrame) -> go.Figure:
    fig = px.line(forecast_df, x="order_month", y="forecast", title="Sales Forecast")
    fig.update_layout(template="plotly_white", xaxis_title="", yaxis_title="Forecast Revenue")
    return fig
