import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

def send_reset_code_email(email, reset_code):
    """Send password reset code via email"""
    try:
        SMTP_SERVER = os.getenv('SMTP_SERVER')
        SMTP_PORT = os.getenv('SMTP_PORT')
        EMAIL_USER = os.getenv('EMAIL_USER')
        EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD')

        msg = MIMEMultipart()
        msg['From'] = EMAIL_USER
        msg['To'] = email
        msg['Subject'] = "Password Reset Code - ZebraStore"

        body = f"""
        Hi, You requested a password reset for your ZebraStore account.
        Your reset code is: {reset_code}
        This code will expire in 1 hour.
        If you didn't request this, please ignore this email.
        Best regards,
        ZebraStore Team
        """

        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(EMAIL_USER, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()

        print(f"Reset code email sent to {email}")

    except Exception as e:
        print(f"Error sending email: {str(e)}")