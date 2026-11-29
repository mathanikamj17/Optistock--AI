import streamlit as st
import sqlite3
import pandas as pd

from config import DB_PATH

st.set_page_config(
    page_title="Reports & Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Reports & Analytics")
st.caption("View sales and inventory performance")

conn = sqlite3.connect(DB_PATH)

# Sales summary
sales = pd.read_sql_query("""
    SELECT
        COUNT(DISTINCT sd.id) AS total_sales,
        COALESCE(SUM(sd.gross_amount), 0) AS total_revenue,
        COALESCE(SUM(sl.qty), 0) AS units_sold
    FROM sales_documents sd
    JOIN sales_lines sl ON sl.document_id = sd.id
    WHERE sd.status = 'posted'
""", conn)

# Product count
product_count = pd.read_sql_query("""
    SELECT COUNT(*) AS total_products
    FROM products
    WHERE is_active = 1
""", conn)

# Stock summary
stock = pd.read_sql_query("""
    SELECT
        COALESCE(SUM(on_hand_qty), 0) AS total_stock
    FROM inventory_balances
""", conn)

# Sales history
history = pd.read_sql_query("""
    SELECT
        sd.week_ending AS Sale_Date,
        s.name AS Store,
        p.name AS Product,
        sl.qty AS Quantity,
        sl.amount AS Total_Amount
    FROM sales_documents sd
    JOIN stores s ON s.store_id = sd.store_id
    JOIN sales_lines sl ON sl.document_id = sd.id
    JOIN products p ON p.id = sl.product_id
    WHERE sd.status = 'posted'
    ORDER BY sd.week_ending DESC
""", conn)

# Stock details
stock_report = pd.read_sql_query("""
    SELECT
        p.name AS Product,
        s.name AS Store,
        ib.on_hand_qty AS Available_Stock,
        p.min_qty AS Minimum_Stock
    FROM inventory_balances ib
    JOIN products p ON p.id = ib.product_id
    JOIN stores s ON s.store_id = ib.store_id
    ORDER BY p.name
""", conn)

conn.close()

# Dashboard metrics
st.subheader("📌 Business Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Products",
    int(product_count.iloc[0]["total_products"])
)

col2.metric(
    "Total Sales",
    int(sales.iloc[0]["total_sales"])
)

col3.metric(
    "Total Revenue",
    f"₹{sales.iloc[0]['total_revenue']:,.2f}"
)

col4.metric(
    "Units Sold",
    int(sales.iloc[0]["units_sold"])
)

st.metric(
    "Available Stock",
    f"{stock.iloc[0]['total_stock']:,.0f}"
)

st.divider()

# Sales report
st.subheader("🛒 Sales Report")

if not history.empty:
    st.dataframe(history, use_container_width=True)

    st.subheader("📈 Sales Chart")

    chart_data = history.groupby(
        "Sale_Date"
    )["Total_Amount"].sum()

    st.line_chart(chart_data)
else:
    st.info("No sales records available yet.")

st.divider()

# Inventory report
st.subheader("📦 Inventory Report")

if not stock_report.empty:
    st.dataframe(stock_report, use_container_width=True)
else:
    st.info("No inventory records available.")