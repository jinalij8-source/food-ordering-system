import streamlit as st
from connect_database import connect_db

st.set_page_config(page_title="Delete Order")
st.title("Delete an Order")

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
    st.info("No orders to delete.")
    st.stop()

selected_order = st.selectbox(
    "Select an order",
    orders,
    format_func=lambda order: (
        f"ID {order[0]} — {order[1]} — {order[2]} x {order[3]}"
    ),
)

with st.form("delete_order_form"):
    confirm = st.checkbox("I confirm that I want to delete this order.")
    submitted = st.form_submit_button("Delete order")

if submitted:
    if not confirm:
        st.error("Tick the confirmation box first.")
    else:
        try:
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM food_order WHERE order_id = %s",
                (selected_order[0],),
            )
            conn.commit()
            cursor.close()
            conn.close()
            st.success(f"Order {selected_order[0]} deleted.")
        except Exception as error:
            st.error(f"Could not delete order: {error}")