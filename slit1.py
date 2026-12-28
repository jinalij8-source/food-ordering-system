import re
import streamlit as st
from connect_database import connect_db
from add_order import add_order

st.set_page_config(
    page_title= "Food Ordering System",
    layout= "wide"
)
st.title("FOOD ORDERING SYSTEM")
st.write("Order your Favourites now!!")

try:
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT food_name, category, price
        FROM food_items
        WHERE availability = TRUE
        ORDER BY food_name
        """
    )
    menu_items = list(dict.fromkeys(cursor.fetchall()))
    cursor.close()
    conn.close()
except Exception as error:
    st.error(f"Could not load the menu: {error}")
    st.stop()

if not menu_items:
    st.warning("No food items are available.")
    st.stop()

categories = sorted({item[1] for item in menu_items})

category = st.selectbox("Category", categories)

category_items = [item for item in menu_items if item[1] == category]

with st.form("order_form"):
    customer_name = st.text_input("Your name")

    selected_item = st.selectbox(
        "Food item",
        category_items,
        format_func=lambda item: f"{item[0]} — ₹{item[2]:.2f}",
    )

    quantity = st.number_input("Quantity", min_value=1, step=1)
    submitted = st.form_submit_button("Place order")

if submitted:
    name = customer_name.strip()

    if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", name):
        st.error("Enter a name using English letters only. Spaces between names are allowed.")
    else:
        try:
            add_order(name, int(quantity), selected_item[0])
            st.success(f"Order placed: {quantity} × {selected_item[0]}")
        except Exception as error:
            st.error(f"Could not place order: {error}")