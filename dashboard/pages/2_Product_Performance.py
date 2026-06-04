from __future__ import annotations

import streamlit as st

from utils import apply_sidebar_filters, format_rs, load_data, stop_if_empty


df = load_data()
filtered = apply_sidebar_filters(df)
stop_if_empty(filtered)

st.title("Product Performance")

top_products = (
    filtered.groupby("Product_Name", as_index=False)
    .agg(Revenue=("Revenue", "sum"), Quantity=("Quantity", "sum"), Orders=("Order_ID", "nunique"))
    .sort_values("Revenue", ascending=False)
    .head(10)
)

best_product = top_products.iloc[0]
metric_1, metric_2, metric_3 = st.columns(3)
metric_1.metric("Top Product", best_product["Product_Name"])
metric_2.metric("Top Product Revenue", format_rs(best_product["Revenue"]))
metric_3.metric("Units Sold", f"{int(best_product['Quantity']):,}")

st.subheader("Top 10 Products by Revenue")
st.bar_chart(top_products.set_index("Product_Name")["Revenue"], use_container_width=True)

st.subheader("Product Leaderboard")
display = top_products.copy()
display["Revenue"] = display["Revenue"].map(format_rs)
st.dataframe(display, use_container_width=True, hide_index=True)
