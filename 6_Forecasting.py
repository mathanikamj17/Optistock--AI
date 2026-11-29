import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

from config import DB_PATH

st.set_page_config(
    page_title="AI Demand Forecasting",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Demand Forecasting")
st.caption("Walmart Historical Sales Forecasting")

st.divider()

st.subheader("📊 Historical Sales Data")

conn = sqlite3.connect(DB_PATH)

sales = pd.read_sql_query("""
    SELECT week_date,
           SUM(weekly_sales) AS total_sales
    FROM weekly_sales
    GROUP BY week_date
    ORDER BY week_date
""", conn)

conn.close()

if sales.empty:
    st.warning("No historical sales data available.")
    st.stop()

sales["week_date"] = pd.to_datetime(sales["week_date"])
sales = sales.sort_values("week_date").reset_index(drop=True)

st.metric(
    "Total Historical Sales",
    f"${sales['total_sales'].sum():,.2f}"
)

st.line_chart(
    sales.set_index("week_date")["total_sales"]
)

st.divider()

st.subheader("🧠 Train Machine Learning Model")

st.write(
    "This demo uses Linear Regression to learn the historical "
    "sales trend and estimate the next four weeks."
)

if st.button("🚀 Train Forecast Model"):

    if len(sales) < 2:
        st.error("Not enough sales records to train.")
        st.stop()

    X = np.arange(len(sales)).reshape(-1, 1)
    y = sales["total_sales"].values

    model = LinearRegression()
    model.fit(X, y)

    st.success("Machine Learning model trained successfully!")

    st.subheader("🔮 Next 4 Weeks Forecast")

    future_X = np.arange(
        len(sales),
        len(sales) + 4
    ).reshape(-1, 1)

    predictions = model.predict(future_X)
    predictions = np.maximum(predictions, 0)

    future_dates = pd.date_range(
        start=sales["week_date"].max(),
        periods=5,
        freq="7D"
    )[1:]

    forecast = pd.DataFrame({
        "Week": future_dates,
        "Predicted Sales": predictions
    })

    st.dataframe(forecast, use_container_width=True)

    st.line_chart(
        forecast.set_index("Week")["Predicted Sales"]
    )

    st.caption(
        "Note: Forecast is based on the historical Walmart dataset "
        "and is a simple trend-based ML demonstration."
    )