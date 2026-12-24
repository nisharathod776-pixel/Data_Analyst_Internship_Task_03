
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Retail Management Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- LOAD DATA ----------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "output" / "pivot_ready_data.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE)

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["month"] = df["date"].dt.strftime("%Y-%m")

    numeric_columns = [
        "quantity", "unit_price", "unit_cost",
        "returned", "net_sales", "net_cost", "gross_profit"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=["date", "region", "category"])
    return df


try:
    df = load_data()
except FileNotFoundError:
    st.error(f"Data file not found: {DATA_FILE}")
    st.stop()
except Exception as error:
    st.error(f"Unable to load data: {error}")
    st.stop()

if df.empty:
    st.warning("No data available.")
    st.stop()

# ---------------- DASHBOARD TITLE ----------------

st.title("📊 Retail Management Dashboard")
st.caption("Sales, Profitability and Returns Analysis")

st.divider()

# ---------------- SIDEBAR FILTERS ----------------

st.sidebar.header("Dashboard Filters")

regions = ["All"] + sorted(df["region"].dropna().unique().tolist())
months = ["All"] + sorted(df["month"].dropna().unique().tolist())

selected_region = st.sidebar.selectbox("Select Region", regions)
selected_month = st.sidebar.selectbox("Select Month", months)

if st.sidebar.button("Reset Filters"):
    st.rerun()

filtered_df = df.copy()

if selected_region != "All":
    filtered_df = filtered_df[
        filtered_df["region"] == selected_region
    ]

if selected_month != "All":
    filtered_df = filtered_df[
        filtered_df["month"] == selected_month
    ]

st.subheader("Key Performance Indicators")

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# ---------------- KPI CALCULATIONS ----------------

total_transactions = len(filtered_df)

returned_transactions = int(filtered_df["returned"].sum())

net_sales = filtered_df["net_sales"].sum()
gross_profit = filtered_df["gross_profit"].sum()

gross_margin = (
    gross_profit / net_sales * 100
    if net_sales != 0 else 0
)

return_rate = (
    returned_transactions / total_transactions * 100
    if total_transactions != 0 else 0
)

# ---------------- KPI CARDS ----------------

col1, col2, col3, col4 = st.columns(4)

col1.metric("Net Sales", f"{net_sales:,.2f}")
col2.metric("Gross Profit", f"{gross_profit:,.2f}")
col3.metric("Gross Margin", f"{gross_margin:.2f}%")
col4.metric("Return Rate", f"{return_rate:.2f}%")

st.caption(
    f"Transactions: {total_transactions:,} | "
    f"Returned: {returned_transactions:,} | "
    f"Date range: {filtered_df['date'].min():%d %b %Y} "
    f"to {filtered_df['date'].max():%d %b %Y}"
)

st.divider()

# ---------------- MONTHLY SALES TREND ----------------

st.subheader("Monthly Sales Trend")

monthly = (
    filtered_df.groupby("month", as_index=False)
    .agg(
        Net_Sales=("net_sales", "sum"),
        Gross_Profit=("gross_profit", "sum")
    )
    .sort_values("month")
)

st.line_chart(
    monthly.set_index("month")[["Net_Sales", "Gross_Profit"]]
)

# ---------------- CATEGORY ANALYSIS ----------------

st.subheader("Category Profitability")

category = (
    filtered_df.groupby("category", as_index=False)
    .agg(
        Net_Sales=("net_sales", "sum"),
        Gross_Profit=("gross_profit", "sum")
    )
    .sort_values("Gross_Profit", ascending=False)
)

st.bar_chart(
    category.set_index("category")[["Net_Sales", "Gross_Profit"]]
)

# ---------------- REGION ANALYSIS ----------------

st.subheader("Regional Performance")

region = (
    filtered_df.groupby("region", as_index=False)
    .agg(
        Net_Sales=("net_sales", "sum"),
        Gross_Profit=("gross_profit", "sum")
    )
    .sort_values("Net_Sales", ascending=False)
)

st.bar_chart(
    region.set_index("region")[["Net_Sales", "Gross_Profit"]]
)

# ---------------- DETAILED DATA ----------------

st.divider()

st.subheader("Transaction Details")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# ---------------- DOWNLOAD ----------------

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Data as CSV",
    data=csv_data,
    file_name="filtered_retail_data.csv",
    mime="text/csv"
)

st.caption("Data source: Task 03 validated pivot-ready dataset.")
