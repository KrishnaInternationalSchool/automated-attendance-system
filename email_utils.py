import os
import smtplib
from email.message import EmailMessage

from email_config import SENDER_EMAIL, SENDER_PASSWORD, SMTP_PORT, SMTP_SERVER


def send_email_with_attachment(receiver_email, subject, body, attachment_path):
    if not receiver_email:
        return False, "Student email is missing."

    if SENDER_EMAIL == "your_email@gmail.com" or SENDER_PASSWORD == "your_app_password":
        return False, "Please update sender email settings in email_config.py first."

    if not os.path.exists(attachment_path):
        return False, f"Attachment not found: {attachment_path}"

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = SENDER_EMAIL
    message["To"] = receiver_email
    message.set_content(body)

    with open(attachment_path, "rb") as file:
        file_data = file.read()
        file_name = os.path.basename(attachment_path)

    message.add_attachment(file_data, maintype="image", subtype="png", filename=file_name)

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(message)
    except Exception as error:
        return False, f"Email sending failed: {error}"

    return True, f"QR email sent successfully to {receiver_email}"
