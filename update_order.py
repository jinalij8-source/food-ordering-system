import re
import streamlit as st
from connect_database import connect_db

st.set_page_config(page_title="Update Order")
st.title("Update an Order")

try:
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT order_id, customer_name, food_item, quantity
        FROM food_order
        ORDER BY order_id DESC
    """)
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
except Exception as error:
    st.error(f"Could not load orders: {error}")
    st.stop()

if not orders:
    st.info("No orders to update.")
    st.stop()

selected = st.selectbox(
    "Choose an order",
    orders,
    format_func=lambda order: (
        f"ID {order[0]} — {order[1]} — {order[2]} x {order[3]}"
    ),
)

order_id, old_name, old_food, old_quantity = selected

try:
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT food_name, category, price
        FROM food_items
        WHERE availability = TRUE
        ORDER BY food_name
    """)
    menu = cursor.fetchall()
    cursor.close()
    conn.close()
except Exception as error:
    st.error(f"Could not load menu: {error}")
    st.stop()

if not menu:
    st.warning("No available food items.")
    st.stop()

categories = sorted({item[1] for item in menu})
category = st.selectbox("Category", categories)
category_items = [item for item in menu if item[1] == category]

with st.form("update_order_form"):
    customer_name = st.text_input("Customer name", value=old_name)
    food_item = st.selectbox(
        "Food item",
        category_items,
        index=next(
            (i for i, item in enumerate(category_items) if item[0] == old_food),
            0,
        ),
        format_func=lambda item: f"{item[0]} — ₹{item[2]:.2f}",
    )
    quantity = st.number_input(
        "Quantity", min_value=1, step=1, value=max(1, old_quantity or 1)
    )
    submitted = st.form_submit_button("Save changes")

if submitted:
    name = customer_name.strip()

    if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", name):
        st.error("Use English letters only; spaces between names are allowed.")
    else:
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE food_order
                SET customer_name = %s, food_item = %s, quantity = %s
                WHERE order_id = %s
                """,
                (name, food_item[0], int(quantity), order_id),
            )
            conn.commit()
            cursor.close()
            conn.close()
            st.success(f"Order {order_id} updated.")
        except Exception as error:
            st.error(f"Could not update order: {error}")