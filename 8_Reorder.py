import streamlit as st
import sqlite3
import pandas as pd

from config import DB_PATH

st.set_page_config(
    page_title="Reorder Recommendations",
    page_icon="📦",
    layout="wide"
)

st.title("📦 Reorder Recommendations")
st.caption("Smart inventory replenishment suggestions")

conn = sqlite3.connect(DB_PATH)

products = pd.read_sql_query("""
    SELECT
        p.id,
        p.name AS Product,
        p.sku AS SKU,
        s.name AS Store,
        ib.on_hand_qty AS Available_Stock,
        ib.on_order_qty AS On_Order,
        p.min_qty AS Minimum_Stock
    FROM inventory_balances ib
    JOIN products p ON p.id = ib.product_id
    JOIN stores s ON s.store_id = ib.store_id
    WHERE p.is_active = 1
    ORDER BY p.name
""", conn)

conn.close()

if products.empty:
    st.warning("No inventory records available.")
    st.info("Add products and update stock first.")

else:
    products["Recommended_Order"] = (
        products["Minimum_Stock"] * 2
        - products["Available_Stock"]
        - products["On_Order"]
    ).clip(lower=0)

    reorder_count = int(
        (products["Recommended_Order"] > 0).sum()
    )

    st.metric("Products to Reorder", reorder_count)

    st.subheader("📋 Reorder List")

    reorder_list = products[
        products["Recommended_Order"] > 0
    ]

    if reorder_list.empty:
        st.success(
            "No reorder required. Stock levels are sufficient!"
        )
    else:
        st.warning("Some products need replenishment.")

        st.dataframe(
            reorder_list[
                [
                    "Product",
                    "SKU",
                    "Store",
                    "Available_Stock",
                    "Minimum_Stock",
                    "On_Order",
                    "Recommended_Order"
                ]
            ],
            use_container_width=True
        )

    st.divider()

    st.subheader("📊 Complete Stock Overview")

    st.dataframe(
        products[
            [
                "Product",
                "Store",
                "Available_Stock",
                "Minimum_Stock",
                "Recommended_Order"
            ]
        ],
        use_container_width=True
    )