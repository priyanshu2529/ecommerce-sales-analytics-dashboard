from __future__ import annotations

import matplotlib.pyplot as plt
import streamlit as st

from utils import apply_sidebar_filters, format_rs, load_data, stop_if_empty


df = load_data()
filtered = apply_sidebar_filters(df)
stop_if_empty(filtered)

st.title("Customers and Payments")

customer_summary = (
    filtered.groupby("Customer_Type", as_index=False)
    .agg(Revenue=("Revenue", "sum"), Orders=("Order_ID", "nunique"))
    .sort_values("Revenue", ascending=False)
)
customer_summary["Average_Order_Value"] = customer_summary["Revenue"] / customer_summary["Orders"]

payment_distribution = filtered["Payment_Method"].value_counts().reset_index()
payment_distribution.columns = ["Payment_Method", "Orders"]

left, right = st.columns(2)
with left:
    st.subheader("Customer Type Revenue")
    st.bar_chart(customer_summary.set_index("Customer_Type")["Revenue"], use_container_width=True)

with right:
    st.subheader("Payment Method Distribution")
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.pie(
        payment_distribution["Orders"],
        labels=payment_distribution["Payment_Method"],
        autopct="%1.1f%%",
        startangle=90,
    )
    ax.axis("equal")
    st.pyplot(fig, use_container_width=True)

st.subheader("Customer Segment Table")
display = customer_summary.copy()
for column in ["Revenue", "Average_Order_Value"]:
    display[column] = display[column].map(format_rs)
st.dataframe(display, use_container_width=True, hide_index=True)
