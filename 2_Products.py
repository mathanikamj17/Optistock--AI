import streamlit as st
import sqlite3
import pandas as pd

from config import DB_PATH

st.set_page_config(
    page_title="Product Management | OptiStock AI",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Product Management")
st.caption("Manage Walmart inventory products")

def get_connection():
    return sqlite3.connect(DB_PATH)

st.subheader("➕ Add New Product")

with st.form("add_product_form"):
    product_name = st.text_input("Product Name")
    sku = st.text_input("Product SKU")
    dept_id = st.number_input("Department ID", min_value=1, step=1)
    price = st.number_input("Selling Price", min_value=0.01)
    cost = st.number_input("Unit Cost", min_value=0.0)
    min_qty = st.number_input("Minimum Stock", min_value=0.0)

    submitted = st.form_submit_button("Add Product")

    if submitted:
        if not product_name.strip() or not sku.strip():
            st.error("Enter Product Name and SKU.")
        else:
            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO products
                    (sku, dept_id, name, reference_unit_price,
                     unit_cost, min_qty)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    sku, int(dept_id), product_name,
                    price, cost, min_qty
                ))

                conn.commit()
                conn.close()

                st.success("Product added successfully!")
                st.rerun()

            except Exception as e:
                st.error(f"Database error: {e}")

st.divider()
st.subheader("📋 Product List")

try:
    conn = get_connection()
    products = pd.read_sql_query("""
        SELECT id, sku, dept_id, name,
               reference_unit_price, unit_cost, min_qty
        FROM products
    """, conn)
    conn.close()

    if not products.empty:
        st.dataframe(products, use_container_width=True)
    else:
        st.info("No products added yet.")

except Exception as e:
    st.error(f"Unable to load products: {e}")