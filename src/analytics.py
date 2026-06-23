"""Business KPI and analytical helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans


def calculate_kpis(orders: pd.DataFrame) -> dict[str, float]:
    """Calculate core business KPIs."""
    total_revenue = float(orders["sales"].sum())
    total_profit = float(orders["profit"].sum())
    total_orders = int(orders["order_id"].nunique())
    total_customers = int(orders["customer_id"].nunique())
    aov = total_revenue / total_orders if total_orders else 0
    return {
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "average_order_value": aov,
        "total_orders": total_orders,
        "total_customers": total_customers,
    }


def top_products(product_summary: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Return the top products by revenue."""
    return product_summary.head(n).copy()


def customer_retention(orders: pd.DataFrame) -> float:
    """Estimate retention as repeat customers over total customers."""
    customer_orders = orders.groupby("customer_id")["order_id"].nunique()
    repeat_customers = int((customer_orders > 1).sum())
    total_customers = int(customer_orders.shape[0])
    return repeat_customers / total_customers if total_customers else 0.0


def segment_customers(customer_summary: pd.DataFrame) -> pd.DataFrame:
    """Create simple customer value segments."""
    df = customer_summary.copy()
    q1, q2 = df["total_revenue"].quantile([0.33, 0.66]).tolist()
    conditions = [
        df["total_revenue"] <= q1,
        df["total_revenue"].between(q1, q2, inclusive="right"),
        df["total_revenue"] > q2,
    ]
    choices = ["Low Value", "Mid Value", "High Value"]
    df["value_segment"] = np.select(conditions, choices, default="Mid Value")
    return df


def cluster_customers(customer_summary: pd.DataFrame, n_clusters: int = 3) -> pd.DataFrame:
    """Cluster customers using revenue and recency features."""
    df = customer_summary.copy()
    features = df[["total_revenue", "total_profit", "avg_order_value", "recency_days"]].fillna(0)
    model = KMeans(n_clusters=n_clusters, random_state=42, n_init="auto")
    df["cluster"] = model.fit_predict(features)
    return df


def forecast_sales(time_summary: pd.DataFrame, periods: int = 6) -> pd.DataFrame:
    """Simple moving-average style forecast for dashboard storytelling."""
    df = time_summary.copy()
    df["forecast"] = df["total_revenue"].rolling(3, min_periods=1).mean()
    last_value = float(df["forecast"].iloc[-1]) if not df.empty else 0.0
    future_months = pd.date_range(df["order_month"].max() + pd.offsets.MonthBegin(1), periods=periods, freq="MS")
    forecast_df = pd.DataFrame({"order_month": future_months, "forecast": [last_value] * periods})
    return pd.concat([df[["order_month", "forecast"]], forecast_df], ignore_index=True)

