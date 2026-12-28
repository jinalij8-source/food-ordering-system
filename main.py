import streamlit as st

st.set_page_config(
    page_title="Food Ordering System",
    layout="wide",
)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if st.session_state.logged_in:
    with st.sidebar:
        st.write(f"Logged in as {st.session_state.user_name}")

        if st.button("Log out"):
            st.session_state.logged_in = False
            st.session_state.user_name = ""
            st.rerun()

    pages = [
        st.Page("slit1.py", title="Place Order"),
        st.Page("view_order.py", title="View Orders"),
        st.Page("total.py", title="Order Totals"),
        st.Page("update_order.py", title="Update Order"),
        st.Page("delete_order.py", title="Delete Order"),
    ]
else:
    pages = [
        st.Page("login.py", title="Login", default=True),
    ]

page = st.navigation(pages)
page.run()