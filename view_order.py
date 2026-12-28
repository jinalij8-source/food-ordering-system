import streamlit as st
from connect_database import connect_db

st.set_page_config(page_title="View Orders")
st.title("All Orders")

try:
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT order_id, customer_name, food_item, quantity
    FROM food_order
    ORDER BY order_id DESC
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    if rows:
        st.dataframe(
            rows,
            column_config={
                0: "Order ID",
                1: "Customer Name",
                2: "Food Item",
                3: "Quantity",
            },
            hide_index=True,
            width=True,
        )
    else:
        st.info("No orders found.")

except Exception as error:
    st.error(f"Could not load orders: {error}")