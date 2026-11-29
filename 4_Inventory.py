import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

from config import DB_PATH

st.set_page_config(
    page_title="Inventory Management",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Inventory Management")
st.caption("Track and manage stock levels")


def get_connection():
    return sqlite3.connect(DB_PATH)


# Load products and stores
conn = get_connection()

products = pd.read_sql_query(
    "SELECT id, name, sku FROM products WHERE is_active = 1",
    conn
)

stores = pd.read_sql_query(
    "SELECT store_id, name FROM stores",
    conn
)

conn.close()

if products.empty:
    st.warning("No products available. Add products first.")
    st.stop()

if stores.empty:
    st.warning("No stores available.")
    st.stop()


# Stock Summary
st.subheader("📊 Inventory Summary")

conn = get_connection()

inventory = pd.read_sql_query("""
    SELECT p.name AS Product,
           s.name AS Store,
           ib.on_hand_qty AS Available_Stock
    FROM inventory_balances ib
    JOIN products p ON p.id = ib.product_id
    JOIN stores s ON s.store_id = ib.store_id
""", conn)

conn.close()

total_products = len(products)
total_stock = (
    inventory["Available_Stock"].sum()
    if not inventory.empty else 0
)

col1, col2 = st.columns(2)
col1.metric("Total Products", total_products)
col2.metric("Total Stock", int(total_stock))

st.divider()

st.subheader("📋 Product Stock Details")

if not inventory.empty:
    st.dataframe(inventory, use_container_width=True)
else:
    st.info("No stock movements yet. Add stock below.")


# Stock Update
st.divider()
st.subheader("➕ Stock Update")

product_options = {
    f"{row['name']} ({row['sku']})": int(row["id"])
    for _, row in products.iterrows()
}

store_options = {
    f"{row['name']} (Store {row['store_id']})": int(row["store_id"])
    for _, row in stores.iterrows()
}

with st.form("stock_form"):

    selected_product = st.selectbox(
        "Select Product",
        list(product_options.keys())
    )

    selected_store = st.selectbox(
        "Select Store",
        list(store_options.keys())
    )

    quantity = st.number_input(
        "Quantity",
        min_value=1,
        step=1
    )

    action = st.selectbox(
        "Stock Type",
        ["Stock In", "Stock Out"]
    )

    submitted = st.form_submit_button("Update Stock")

    if submitted:
        product_id = product_options[selected_product]
        store_id = store_options[selected_store]

        conn = get_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT on_hand_qty
                FROM inventory_balances
                WHERE store_id = ? AND product_id = ?
            """, (store_id, product_id))

            result = cursor.fetchone()
            current_stock = result[0] if result else 0

            if action == "Stock Out" and quantity > current_stock:
                st.error("Not enough stock available!")
            else:
                change = quantity if action == "Stock In" else -quantity

                cursor.execute("""
                    INSERT INTO inventory_balances
                    (store_id, product_id, on_hand_qty)
                    VALUES (?, ?, ?)
                    ON CONFLICT(store_id, product_id)
                    DO UPDATE SET
                    on_hand_qty = on_hand_qty + excluded.on_hand_qty,
                    updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                """, (store_id, product_id, change))

                movement_type = (
                    "RECEIPT" if action == "Stock In" else "ISSUE"
                )

                cursor.execute("""
                    INSERT INTO inventory_movements
                    (store_id, product_id, movement_type,
                     qty, movement_date, note)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    store_id,
                    product_id,
                    movement_type,
                    quantity,
                    date.today().isoformat(),
                    action
                ))

                conn.commit()
                st.success("Stock updated successfully!")
                st.rerun()

        except Exception as e:
            conn.rollback()
            st.error(f"Database error: {e}")

        finally:
            conn.close()