import streamlit as st
import sqlite3
import pandas as pd

from config import DB_PATH

st.set_page_config(
    page_title="Supplier Management | OptiStock AI",
    page_icon="🏢",
    layout="wide"
)

st.title("🏢 Supplier Management")
st.caption("Manage supplier details and information")

def get_connection():
    return sqlite3.connect(DB_PATH)

# Add Supplier
st.subheader("➕ Add New Supplier")

with st.form("supplier_form"):

    col1, col2 = st.columns(2)

    with col1:
        supplier_name = st.text_input("Supplier Name")
        contact = st.text_input("Contact Number")

    with col2:
        email = st.text_input("Email Address")
        address = st.text_area("Address")

    submitted = st.form_submit_button("Add Supplier")

    if submitted:
        if not supplier_name.strip():
            st.error("Please enter supplier name.")
        else:
            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO suppliers
                    (supplier_name, contact, email, address)
                    VALUES (?, ?, ?, ?)
                """, (supplier_name, contact, email, address))

                conn.commit()
                conn.close()

                st.success("Supplier added successfully!")

            except Exception as e:
                st.error(f"Database error: {e}")

st.divider()

# Supplier List
st.subheader("📋 Supplier List")

try:
    conn = get_connection()

    suppliers = pd.read_sql_query(
        "SELECT * FROM suppliers",
        conn
    )

    conn.close()

    if not suppliers.empty:
        st.dataframe(suppliers, use_container_width=True)
    else:
        st.info("No suppliers added yet.")

except Exception as e:
    st.error(f"Unable to load suppliers: {e}")