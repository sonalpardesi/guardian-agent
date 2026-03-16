import os
import re
import base64
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from bs4 import BeautifulSoup
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials


def extract_otp(text):
    """
    Extract Amazon OTP codes reliably.
    """
    
    # Most Amazon OTPs are 6 digits
    otp_patterns = [
        r"\b\d{6}\b",   # standard OTP
        r"\b\d{4,8}\b"  # fallback
    ]

    for pattern in otp_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group()

    return None


def get_email_body(payload):
    """
    Extract readable text from Gmail payload (Text and HTML fallback)
    """
    # 1. Check for parts (Multipart emails)
    if 'parts' in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                data = part['body'].get('data')
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8')
            elif part['mimeType'] == 'text/html':
                data = part['body'].get('data')
                if data:
                    html = base64.urlsafe_b64decode(data).decode('utf-8')
                    # HTML se kachra saaf karke sirf text nikalne ke liye
                    return BeautifulSoup(html, "html.parser").get_text(separator=' ')

    # 2. Check direct body (Simple emails)
    if payload.get('body', {}).get('data'):
        data = payload['body']['data']
        body = base64.urlsafe_b64decode(data).decode('utf-8')
        if "<html" in body.lower() or "<div>" in body.lower():
            return BeautifulSoup(body, "html.parser").get_text(separator=' ')
        return body

    return ""


def search_amazon_emails():
    """
    Scan authorized Gmail accounts for Amazon activity
    and detect possible OTP codes.
    """
    print("\n[SYSTEM] Agent calling Gmail API Tool...")

    accounts = {
        "sonalpardesi22@gmail.com": "token_sonal.json",
        "foodcorpltd@gmail.com": "token_foodcorp.json"
    }

    results = []

    for email, token_file in accounts.items():

        if not os.path.exists(token_file):
            continue

        try:
            creds = Credentials.from_authorized_user_file(token_file)

            service = build("gmail", "v1", credentials=creds)

            # Search latest Amazon email
            response = service.users().messages().list(
                userId="me",
                q="from:amazon OR subject:Amazon",
                maxResults=1
            ).execute()

            messages = response.get("messages", [])

            if not messages:
                results.append(
                    f"Account: {email} | Status: Connected | No Amazon emails found."
                )
                continue

            latest_msg = service.users().messages().get(
                userId="me",
                id=messages[0]["id"],
                format="full"
            ).execute()

            payload = latest_msg.get("payload", {})
            headers = payload.get("headers", [])

            date = next(
                (h["value"] for h in headers if h["name"] == "Date"),
                "Unknown Date"
            )

            subject = next(
                (h["value"] for h in headers if h["name"] == "Subject"),
                "No Subject"
            )

            # Extract full body if possible
            body = get_email_body(payload)
            snippet = body if body else latest_msg.get("snippet", "")

            otp = extract_otp(snippet)

            # Convert timestamp
            try:
                email_time = parsedate_to_datetime(date)
                age_seconds = (
                    datetime.now(timezone.utc) - email_time
                ).total_seconds()
            except Exception:
                age_seconds = None

            if age_seconds and age_seconds > 300:
                otp_status = "OTP email mila hai lekin yeh purana hai. Naya code mangwaiye."
            else:
                otp_status = f"Possible OTP detected: {otp}" if otp else "No OTP found."

            results.append(
                f"Account: {email}\n"
                f"  - Latest Date: {date}\n"
                f"  - Subject: {subject}\n"
                f"  - Email Preview: {snippet[:120]}\n"
                f"  - OTP Status: {otp_status}"
            )

        except Exception as e:
            results.append(
                f"Account: {email} | Error: Could not access mailbox."
            )

    if not results:
        return "No authorized Gmail accounts found."
    print(f"[SUCCESS] Processed {len(results)} accounts.")

    return "\n---\n".join(results)
    