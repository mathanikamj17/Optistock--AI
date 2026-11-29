import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

from config import DB_PATH

st.set_page_config(
    page_title="Sales Management | OptiStock AI",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 Sales Management")
st.caption("Record and manage product sales")


def get_connection():
    return sqlite3.connect(DB_PATH)


# Load products and stores
conn = get_connection()

products = pd.read_sql_query("""
    SELECT id, name, reference_unit_price
    FROM products
    WHERE is_active = 1
""", conn)

stores = pd.read_sql_query("""
    SELECT store_id, name
    FROM stores
""", conn)

conn.close()

if products.empty or stores.empty:
    st.warning("Please add products and stores first.")
    st.stop()


st.subheader("➕ Create New Sale")

product_options = {
    row["name"]: int(row["id"])
    for _, row in products.iterrows()
}

store_options = {
    f'{row["name"]} (Store {row["store_id"]})': int(row["store_id"])
    for _, row in stores.iterrows()
}

with st.form("sales_form"):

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

    sale_date = st.date_input(
        "Sale Date",
        value=date.today()
    )

    price = float(
        products.loc[
            products["name"] == selected_product,
            "reference_unit_price"
        ].iloc[0]
    )

    total = price * quantity

    st.write(f"Unit Price: ₹{price:.2f}")
    st.write(f"Total Amount: ₹{total:.2f}")

    submitted = st.form_submit_button("Save Sale")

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

            if quantity > current_stock:
                st.error("Not enough stock available!")

            else:
                cursor.execute("""
                    INSERT INTO sales_documents
                    (store_id, week_ending, is_holiday,
                     gross_amount, source, status)
                    VALUES (?, ?, 0, ?, 'posted', 'posted')
                """, (
                    store_id,
                    sale_date.isoformat(),
                    total
                ))

                document_id = cursor.lastrowid

                cursor.execute("""
                    INSERT INTO sales_lines
                    (document_id, product_id, amount, qty, unit_price)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    document_id,
                    product_id,
                    total,
                    quantity,
                    price
                ))

                cursor.execute("""
                    UPDATE inventory_balances
                    SET on_hand_qty = on_hand_qty - ?,
                        updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                    WHERE store_id = ? AND product_id = ?
                """, (quantity, store_id, product_id))

                cursor.execute("""
                    INSERT INTO inventory_movements
                    (store_id, product_id, movement_type,
                     qty, movement_date, note)
                    VALUES (?, ?, 'ISSUE', ?, ?, 'Sales')
                """, (
                    store_id,
                    product_id,
                    quantity,
                    sale_date.isoformat()
                ))

                conn.commit()
                st.success("Sale recorded successfully!")
                st.rerun()

        except Exception as e:
            conn.rollback()
            st.error(f"Database error: {e}")

        finally:
            conn.close()


st.divider()
st.subheader("📋 Sales History")

conn = get_connection()

history = pd.read_sql_query("""
    SELECT sd.id AS Sale_ID,
           s.name AS Store,
           p.name AS Product,
           sl.qty AS Quantity,
           sl.unit_price AS Unit_Price,
           sl.amount AS Total_Amount,
           sd.week_ending AS Sale_Date
    FROM sales_documents sd
    JOIN stores s ON s.store_id = sd.store_id
    JOIN sales_lines sl ON sl.document_id = sd.id
    JOIN products p ON p.id = sl.product_id
    WHERE sd.status = 'posted'
    ORDER BY sd.id DESC
""", conn)

conn.close()

if not history.empty:
    st.dataframe(history, use_container_width=True)
else:
    st.info("No sales records yet.")