from __future__ import annotations

import streamlit as st

from utils import apply_sidebar_filters, format_rs, load_data, stop_if_empty


df = load_data()
filtered = apply_sidebar_filters(df)
stop_if_empty(filtered)

st.title("Data Explorer")

st.subheader("Filtered Dataset")
display = filtered.sort_values("Order_Date", ascending=False).copy()
display["Revenue"] = display["Revenue"].map(format_rs)
display["Unit_Price"] = display["Unit_Price"].map(format_rs)
st.dataframe(display, use_container_width=True, hide_index=True)

st.download_button(
    "Download Filtered Data",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_ecommerce_sales.csv",
    mime="text/csv",
)
