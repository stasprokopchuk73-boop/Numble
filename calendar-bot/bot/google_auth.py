import json

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

from .crypto import read_secret, write_secret

# Least privilege: manage events only, not the whole Google account.
SCOPES = ["https://www.googleapis.com/auth/calendar.events"]


def load_credentials(token_file: str, key: str) -> Credentials:
    creds = Credentials.from_authorized_user_info(json.loads(read_secret(token_file, key)), SCOPES)
    if not creds.valid:
        creds.refresh(Request())
        write_secret(token_file, creds.to_json(), key)
    return creds
