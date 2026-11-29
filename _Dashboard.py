import streamlit as st
import sqlite3
import pandas as pd

from config import DB_PATH

st.set_page_config(
    page_title="OptiStock AI",
    page_icon="📦",
    layout="wide"
)

# Database connection
def get_data(query):
    conn = sqlite3.connect(DB_PATH)
    try:
        return pd.read_sql_query(query, conn)
    finally:
        conn.close()

# Dashboard title
st.title("📦 OptiStock AI")
st.caption("AI-Powered Inventory Management & Demand Forecasting")

st.divider()

# Load database counts
try:
    stores = get_data("SELECT COUNT(*) AS total FROM stores").iloc[0, 0]
    sales = get_data("SELECT COUNT(*) AS total FROM weekly_sales").iloc[0, 0]
    departments = get_data(
        "SELECT COUNT(*) AS total FROM departments"
    ).iloc[0, 0]

except Exception as e:
    st.error(f"Database error: {e}")
    st.stop()

# KPI Cards
col1, col2, col3 = st.columns(3)

col1.metric("Total Stores", f"{stores:,}")
col2.metric("Sales Records", f"{sales:,}")
col3.metric("Departments", f"{departments:,}")

st.divider()

# Sales Analytics
st.subheader("📊 Sales Analytics")

sales_data = get_data("""
    SELECT week_date, SUM(weekly_sales) AS total_sales
    FROM weekly_sales
    GROUP BY week_date
    ORDER BY week_date
""")

if not sales_data.empty:
    sales_data["week_date"] = pd.to_datetime(sales_data["week_date"])
    st.line_chart(
        sales_data.set_index("week_date")["total_sales"]
    )
else:
    st.info("No sales data available.")

# Recent sales
st.subheader("📋 Recent Sales Records")

recent_sales = get_data("""
    SELECT store_id, dept_id, week_date, weekly_sales
    FROM weekly_sales
    ORDER BY week_date DESC
    LIMIT 10
""")

st.dataframe(recent_sales, use_container_width=True)

st.caption("OptiStock AI | Inventory Intelligence System")