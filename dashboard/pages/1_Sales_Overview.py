from __future__ import annotations

import streamlit as st

from utils import apply_sidebar_filters, load_data, render_kpis, stop_if_empty


df = load_data()
filtered = apply_sidebar_filters(df)
stop_if_empty(filtered)

st.title("Sales Overview")
render_kpis(filtered)

sales_trend = filtered.groupby("Month", as_index=False)["Revenue"].sum()
category_revenue = (
    filtered.groupby("Category", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
)
regional_revenue = (
    filtered.groupby("Region", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
)

trend_col, category_col = st.columns(2)
with trend_col:
    st.subheader("Sales Trend")
    st.line_chart(sales_trend.set_index("Month")["Revenue"], use_container_width=True)

with category_col:
    st.subheader("Category Revenue")
    st.bar_chart(category_revenue.set_index("Category")["Revenue"], use_container_width=True)

st.subheader("Regional Revenue")
st.bar_chart(regional_revenue.set_index("Region")["Revenue"], use_container_width=True)
