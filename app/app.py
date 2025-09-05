import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="NYC RealCost", layout="wide")

st.title("NYC RealCost — Household Cost of Living")

st.markdown(
    "Pick a household type, income, and borough. We'll estimate a tailored cost-of-living index and show category contributions."
)

with st.sidebar:
    household = st.selectbox("Household type", ["Single adult", "Couple no kids", "Family with kids", "Senior"], index=0)
    income = st.number_input("Household annual income ($)", min_value=10000, max_value=500000, value=80000, step=5000)
    borough = st.selectbox("Borough", ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"], index=1)

st.info("This is an MVP view. Data downloaders and index computation will populate charts as data is fetched.")

col1, col2 = st.columns(2)
with col1:
    st.subheader("Tailored Cost of Living Index (prototype)")
    st.line_chart(pd.DataFrame({"Index": []}))

with col2:
    st.subheader("Category Contributions (prototype)")
    st.bar_chart(pd.DataFrame({"Contribution": []}))


