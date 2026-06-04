from __future__ import annotations

import streamlit as st


st.set_page_config(
    page_title="E-Commerce Sales Analytics Dashboard",
    page_icon=":bar_chart:",
    layout="wide",
)

pages = [
    st.Page("home.py", title="Home"),
    st.Page("pages/1_Sales_Overview.py", title="Sales Overview"),
    st.Page("pages/2_Product_Performance.py", title="Product Performance"),
    st.Page("pages/3_Customers_and_Payments.py", title="Customers and Payments"),
    st.Page("pages/4_Data_Explorer.py", title="Data Explorer"),
]

navigation = st.navigation(pages)
navigation.run()
