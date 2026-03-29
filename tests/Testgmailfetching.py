import os
import base64
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

# Scope for read-only Gmail access
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

TOKEN_FILE = "token.json"
CREDS_FILE = "credentials.json"


def get_credentials():
    creds = None

    # Load saved token if exists
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    # If no valid creds → login
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(CREDS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)

        # Save token for reuse
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return creds


def get_header(headers, name):
    for h in headers:
        if h["name"] == name:
            return h["value"]
    return ""


def main():
    creds = get_credentials()

    service = build("gmail", "v1", credentials=creds)

    # Fetch latest 5 emails
    result = service.users().messages().list(
        userId="me",
        maxResults=100
    ).execute()

    messages = result.get("messages", [])

    if not messages:
        print("No emails found.")
        return

    print("\n📩 Latest Emails:\n")

    for msg in messages:
        full_msg = service.users().messages().get(
            userId="me",
            id=msg["id"]
        ).execute()

        headers = full_msg["payload"]["headers"]

        subject = get_header(headers, "Subject")
        sender = get_header(headers, "From")

        print(f"ID: {msg['id']}")
        print(f"From: {sender}")
        print(f"Subject: {subject}")
        print("-" * 50)


if __name__ == "__main__":
    main()