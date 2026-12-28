import smtplib
import ssl

try:
    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=30,
        context=ssl.create_default_context(),
    ) as server:
        print("SSL connection successful")
        print("Gmail response:", server.noop())

except Exception as error:
    print(type(error).__name__, error)