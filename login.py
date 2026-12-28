import re
import os
import random
import smtplib
import ssl
import time
from email.message import EmailMessage
from connect_database import connect_db
import streamlit as st

def generate_otp():
    return f"{random.randint(0, 9999):04d}"


def send_otp_email(recipient_email, otp):
    sender = os.environ.get("GMAIL_ADDRESS", "").strip()
    app_password = os.environ.get("GMAIL_APP_PASSWORD", "").replace(" ", "")

    if not sender or not app_password:
        raise RuntimeError("GMAIL_ADDRESS or GMAIL_APP_PASSWORD is missing.")

    message = EmailMessage()
    message["Subject"] = "Your Food Ordering System OTP"
    message["From"] = sender
    message["To"] = recipient_email
    message.set_content(f"Your OTP is {otp}. It expires in 5 minutes.")

    stage = "connecting"
    try:
        context = ssl.create_default_context()

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465,
            timeout=30,
            context=context,
        ) as server:
            stage = "Gmail login"
            server.login(sender, app_password)

            stage = "sending email"
            server.send_message(message)

    except Exception as error:
        raise RuntimeError(
            f"{stage} failed ({type(error).__name__}): {error}"
        ) from error


st.set_page_config(page_title="Food Ordering System Login")
st.title("Food Ordering System Login")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "otp" not in st.session_state:
    st.session_state.otp = None

if st.session_state.logged_in:
    st.success(f"Logged in as {st.session_state.user_name}")

    if st.button("Log out"):
        st.session_state.logged_in = False
        st.session_state.otp = None
        st.rerun()

    st.stop()

with st.form("details_form"):
    name = st.text_input("Your name")
    email = st.text_input("Your Gmail address")
    send_button = st.form_submit_button("Send OTP")

if send_button:
    name = name.strip()
    email = email.strip()

    if not name:
        st.error("Enter your name.")
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        st.error("Enter a valid email address.")
    else:
        try:
            otp = generate_otp()
            send_otp_email(email, otp)

            st.session_state.otp = otp
            st.session_state.otp_name = name
            st.session_state.otp_email = email
            st.session_state.otp_expiry = time.time() + 300
            st.session_state.otp_attempts = 0

            st.success("OTP sent to your email.")

        except KeyError:
            st.error("Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in PowerShell first.")
        except Exception as error:
            st.error(f"Could not send OTP: {error}")

if st.session_state.otp:
    st.subheader("Verify your email")

    with st.form("verify_form"):
        entered_otp = st.text_input("Enter the 4-digit OTP")
        verify_button = st.form_submit_button("Verify OTP")

    if verify_button:
        if time.time() > st.session_state.otp_expiry:
            st.session_state.otp = None
            st.error("OTP expired. Please request a new one.")

        elif st.session_state.otp_attempts >= 5:
            st.session_state.otp = None
            st.error("Too many attempts. Please request a new OTP.")

        elif entered_otp.strip() != st.session_state.otp:
            st.session_state.otp_attempts += 1
            st.error("Incorrect OTP.")

        else:
            try:
                conn = connect_db()
                cursor = conn.cursor()

                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS email_users (
                        email VARCHAR(150) PRIMARY KEY,
                        name VARCHAR(100) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
""")

                cursor.execute(
                    """
                    INSERT INTO email_users (email, name)
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE name = VALUES(name)
                    """,
                    (st.session_state.otp_email, st.session_state.otp_name),
)

                conn.commit()
                cursor.close()
                conn.close()

                st.session_state.logged_in = True
                st.session_state.user_name = st.session_state.otp_name
                st.session_state.otp = None

                st.success("Email verified. Login successful.")
                st.rerun()

            except Exception as error:
                st.error(f"Could not save user details: {error}")