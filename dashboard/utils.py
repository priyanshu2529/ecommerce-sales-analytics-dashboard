from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "ecommerce_sales_cleaned.csv"
INSIGHTS_PATH = PROJECT_ROOT / "report" / "business_insights.json"


def format_rs(value: float) -> str:
    return f"Rs {value:,.2f}"


@st.cache_data
def load_data() -> pd.DataFrame:
    data = pd.read_csv(DATA_PATH, parse_dates=["Order_Date"])
    data["Month"] = data["Order_Date"].dt.to_period("M").dt.to_timestamp()
    return data


def apply_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    with st.sidebar:
        st.header("Filters")
        selected_regions = st.multiselect(
            "Region",
            options=sorted(df["Region"].unique()),
            default=sorted(df["Region"].unique()),
        )
        selected_categories = st.multiselect(
            "Category",
            options=sorted(df["Category"].unique()),
            default=sorted(df["Category"].unique()),
        )
        selected_customer_types = st.multiselect(
            "Customer Type",
            options=sorted(df["Customer_Type"].unique()),
            default=sorted(df["Customer_Type"].unique()),
        )

    return df[
        df["Region"].isin(selected_regions)
        & df["Category"].isin(selected_categories)
        & df["Customer_Type"].isin(selected_customer_types)
    ]


def render_kpis(df: pd.DataFrame) -> None:
    total_revenue = df["Revenue"].sum()
    total_orders = df["Order_ID"].nunique()
    average_order_value = total_revenue / total_orders if total_orders else 0

    kpi_1, kpi_2, kpi_3 = st.columns(3)
    kpi_1.metric("Total Revenue", format_rs(total_revenue))
    kpi_2.metric("Total Orders", f"{total_orders:,}")
    kpi_3.metric("Average Order Value", format_rs(average_order_value))


def stop_if_empty(df: pd.DataFrame) -> None:
    if df.empty:
        st.warning("No records match the selected filters.")
        st.stop()
