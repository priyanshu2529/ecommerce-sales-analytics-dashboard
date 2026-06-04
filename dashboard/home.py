from __future__ import annotations

import json

import streamlit as st

from utils import INSIGHTS_PATH, apply_sidebar_filters, format_rs, load_data, render_kpis, stop_if_empty


df = load_data()
filtered = apply_sidebar_filters(df)

st.title("E-Commerce Sales Analytics Dashboard")
st.caption("Portfolio analytics dashboard for sales, products, customers, payments, and regional performance.")

stop_if_empty(filtered)
render_kpis(filtered)

st.divider()

insights = json.loads(INSIGHTS_PATH.read_text(encoding="utf-8"))

left, right = st.columns([1.1, 0.9])
with left:
    st.subheader("Executive Snapshot")
    st.write(
        f"The dashboard analyzes {filtered['Order_ID'].nunique():,} filtered orders "
        f"with total revenue of {format_rs(filtered['Revenue'].sum())}."
    )
    st.write(f"Best category: **{insights['best_category']['name']}**")
    st.write(f"Best region: **{insights['best_region']['name']}**")
    st.write(f"Top product: **{insights['highest_revenue_products'][0]['name']}**")

with right:
    st.subheader("Open Dashboard Pages")
    st.markdown("[Sales Overview](./Sales_Overview)")
    st.markdown("[Product Performance](./Product_Performance)")
    st.markdown("[Customers and Payments](./Customers_and_Payments)")
    st.markdown("[Data Explorer](./Data_Explorer)")

st.subheader("Monthly Sales Trend")
sales_trend = filtered.groupby("Month", as_index=False)["Revenue"].sum()
st.line_chart(sales_trend.set_index("Month")["Revenue"], use_container_width=True)
