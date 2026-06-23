"""Data loading and preprocessing utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass
class DataBundle:
    """Container for cleaned analytics data and derived tables."""

    orders: pd.DataFrame
    customer_summary: pd.DataFrame
    product_summary: pd.DataFrame
    segment_summary: pd.DataFrame
    time_summary: pd.DataFrame


def _load_raw_data(data_dir: Path) -> pd.DataFrame:
    """Load the raw dataset or create a demo dataset if none is present."""
    csv_path = data_dir / "sales_data.csv"
    if csv_path.exists():
        return pd.read_csv(csv_path)

    demo_path = data_dir / "sample_superstore_demo.csv"
    if demo_path.exists():
        return pd.read_csv(demo_path)

    raise FileNotFoundError(
        "No dataset found. Place a sales CSV at data/sales_data.csv or use the provided demo CSV."
    )


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw sales data and engineer useful fields."""
    data = df.copy()
    data.columns = [c.strip().lower().replace(" ", "_") for c in data.columns]

    rename_map = {
        "order_date": "order_date",
        "ship_date": "ship_date",
        "customer_id": "customer_id",
        "customer_name": "customer_name",
        "segment": "segment",
        "country": "country",
        "state": "state",
        "city": "city",
        "region": "region",
        "category": "category",
        "sub-category": "sub_category",
        "sub_category": "sub_category",
        "product_name": "product_name",
        "sales": "sales",
        "quantity": "quantity",
        "discount": "discount",
        "profit": "profit",
        "postal_code": "postal_code",
        "ship_mode": "ship_mode",
    }
    data = data.rename(columns=rename_map)

    for col in ["order_date", "ship_date"]:
        if col in data.columns:
            data[col] = pd.to_datetime(data[col], errors="coerce")

    numeric_cols = [c for c in ["sales", "quantity", "discount", "profit", "postal_code"] if c in data.columns]
    for col in numeric_cols:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    text_cols = [c for c in data.columns if data[c].dtype == "object"]
    for col in text_cols:
        data[col] = data[col].fillna("Unknown").astype(str).str.strip()

    for col in numeric_cols:
        data[col] = data[col].fillna(data[col].median())

    data = data.drop_duplicates()
    data = data[data["sales"] >= 0].copy()
    if "profit" in data.columns:
        profit_q1 = data["profit"].quantile(0.25)
        profit_q3 = data["profit"].quantile(0.75)
        iqr = profit_q3 - profit_q1
        lower = profit_q1 - 3 * iqr
        upper = profit_q3 + 3 * iqr
        data["profit"] = data["profit"].clip(lower, upper)

    data["order_month"] = data["order_date"].dt.to_period("M").dt.to_timestamp()
    data["order_year"] = data["order_date"].dt.year
    data["profit_margin"] = np.where(data["sales"] > 0, data["profit"] / data["sales"], 0)
    data["order_value"] = data["sales"]
    return data


def build_data_bundle(data_dir: Path) -> DataBundle:
    """Load, clean, and aggregate analytics tables."""
    raw = _load_raw_data(data_dir)
    orders = clean_sales_data(raw)

    customer_summary = (
        orders.groupby(["customer_id", "customer_name", "segment"], dropna=False)
        .agg(
            total_revenue=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_orders=("order_id", "nunique"),
            avg_order_value=("order_value", "mean"),
            last_order_date=("order_date", "max"),
        )
        .reset_index()
    )
    customer_summary["recency_days"] = (orders["order_date"].max() - customer_summary["last_order_date"]).dt.days

    product_summary = (
        orders.groupby(["category", "sub_category", "product_name"], dropna=False)
        .agg(
            total_revenue=("sales", "sum"),
            total_profit=("profit", "sum"),
            units_sold=("quantity", "sum"),
            avg_discount=("discount", "mean"),
            order_count=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )

    segment_summary = (
        orders.groupby("segment", dropna=False)
        .agg(
            total_revenue=("sales", "sum"),
            total_profit=("profit", "sum"),
            order_count=("order_id", "nunique"),
            avg_order_value=("order_value", "mean"),
            profit_margin=("profit_margin", "mean"),
        )
        .reset_index()
    )

    time_summary = (
        orders.groupby("order_month", dropna=False)
        .agg(
            total_revenue=("sales", "sum"),
            total_profit=("profit", "sum"),
            order_count=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values("order_month")
    )
    time_summary["sales_growth"] = time_summary["total_revenue"].pct_change().fillna(0)

    return DataBundle(
        orders=orders,
        customer_summary=customer_summary,
        product_summary=product_summary,
        segment_summary=segment_summary,
        time_summary=time_summary,
    )

