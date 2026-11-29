import streamlit as st
import sqlite3
import pandas as pd

from config import DB_PATH

st.set_page_config(
    page_title="Low Stock Alerts",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 Low Stock Alerts")
st.caption("Monitor products with low inventory")

conn = sqlite3.connect(DB_PATH)

alerts = pd.read_sql_query("""
    SELECT
        p.name AS Product,
        p.sku AS SKU,
        s.name AS Store,
        ib.on_hand_qty AS Available_Stock,
        p.min_qty AS Minimum_Stock
    FROM inventory_balances ib
    JOIN products p ON p.id = ib.product_id
    JOIN stores s ON s.store_id = ib.store_id
    WHERE ib.on_hand_qty <= p.min_qty
    ORDER BY ib.on_hand_qty ASC
""", conn)

conn.close()

if alerts.empty:
    st.success("All products have sufficient stock!")
    st.info("No low-stock alerts found.")
else:
    st.metric("Low Stock Products", len(alerts))

    st.warning("Some products need restocking!")

    st.dataframe(
        alerts,
        use_container_width=True
    )

    st.subheader("📦 Reorder Suggestions")

    for _, item in alerts.iterrows():
        required_qty = max(
            0,
            item["Minimum_Stock"] * 2 - item["Available_Stock"]
        )

        st.write(
            f"**{item['Product']}** - "
            f"Store: {item['Store']} - "
            f"Suggested Reorder: {required_qty:g}"
        )