import os
import django
import sys

# Add the project root to the python path
sys.path.append(os.getcwd())

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.conf import settings
from django.core.mail import send_mail

def test_email():
    print("----------------------------------------------------------------")
    print("Testing Email Configuration")
    print("----------------------------------------------------------------")
    
    email_user = os.environ.get('EMAIL_HOST_USER')
    email_pass = os.environ.get('EMAIL_HOST_PASSWORD')
    
    print(f"EMAIL_HOST_USER: {email_user}")
    print(f"EMAIL_HOST_PASSWORD: {'*' * len(email_pass) if email_pass else 'NOT SET'}")
    
    if not email_user or not email_pass:
        print("\n[ERROR] Environment variables EMAIL_HOST_USER or EMAIL_HOST_PASSWORD are missing.")
        print("Please set them in your terminal using:")
        print("  Windows (PowerShell): $env:EMAIL_HOST_USER='your_email'")
        print("  Windows (CMD): set EMAIL_HOST_USER=your_email")
        return

    recipient = email_user # Send to yourself to test
    subject = 'Test Email from LeaveLink'
    message = 'If you are reading this, your email configuration is working correctly!'
    
    print(f"\nAttempting to send email to: {recipient}...")
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [recipient],
            fail_silently=False,
        )
        print("\n[SUCCESS] Email sent successfully!")
        print("Check your inbox (and spam folder).")
    except Exception as e:
        print(f"\n[FAILURE] Could not send email.")
        print(f"Error: {e}")
        print("\nTroubleshooting Tips:")
        print("1. If using Gmail, ensure you are using an 'App Password', not your login password.")
        print("2. Ensure 'Less secure app access' is handled if applicable (mostly deprecated, use App Passwords).")
        print("3. Check firewall/antivirus settings.")

if __name__ == "__main__":
    test_email()
