import pandas as pd
import streamlit as st

from connect_database import connect_db

st.title("Order Totals")

try:
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            o.order_id,
            o.customer_name,
            o.food_item,
            o.quantity,
            p.price AS unit_price
        FROM food_order AS o
        LEFT JOIN (
            SELECT food_name, MAX(price) AS price
            FROM food_items
            GROUP BY food_name
        ) AS p
            ON p.food_name = o.food_item
        ORDER BY o.order_id DESC
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

except Exception as error:
    st.error(f"Could not load order totals: {error}")
    st.stop()

if not rows:
    st.info("No orders found.")
    st.stop()

orders = pd.DataFrame(
    rows,
    columns=["Order ID", "Customer Name", "Food Item", "Quantity", "Unit Price"],
)

orders["Quantity"] = pd.to_numeric(
    orders["Quantity"], errors="coerce"
).fillna(0)

orders["Unit Price"] = pd.to_numeric(
    orders["Unit Price"], errors="coerce"
)

missing_price = orders["Unit Price"].isna().any()
orders["Unit Price"] = orders["Unit Price"].fillna(0)
orders["Line Total"] = orders["Quantity"] * orders["Unit Price"]

order_count = len(orders)
quantity_total = int(orders["Quantity"].sum())
grand_total = orders["Line Total"].sum()

col1, col2, col3 = st.columns(3)
col1.metric("Number of orders", order_count)
col2.metric("Items ordered", quantity_total)
col3.metric("Total amount", f"₹{grand_total:,.2f}")

if missing_price:
    st.warning("Some ordered items were not found in food_items, so their price is counted as ₹0.")

display_orders = orders.copy()
display_orders["Unit Price"] = display_orders["Unit Price"].map(
    lambda price: f"₹{price:,.2f}"
)
display_orders["Line Total"] = display_orders["Line Total"].map(
    lambda total: f"₹{total:,.2f}"
)

st.subheader("Order-wise totals")
st.dataframe(display_orders, hide_index=True, use_container_width=True)