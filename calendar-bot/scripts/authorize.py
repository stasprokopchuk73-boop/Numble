"""One-time Google authorization. Run on your own machine (it opens a browser).

    python -m scripts.authorize
"""
import re
from pathlib import Path

from cryptography.fernet import Fernet
from google_auth_oauthlib.flow import InstalledAppFlow

from bot.config import get_settings
from bot.crypto import write_secret
from bot.google_auth import SCOPES


def main() -> None:
    s = get_settings()
    key = s.token_encryption_key
    if not key:
        key = Fernet.generate_key().decode()
        env = Path(".env")
        text = env.read_text() if env.exists() else ""
        if re.search(r"^TOKEN_ENCRYPTION_KEY=", text, re.M):
            text = re.sub(r"^TOKEN_ENCRYPTION_KEY=.*$", f"TOKEN_ENCRYPTION_KEY={key}", text, flags=re.M)
        else:
            text += f"\nTOKEN_ENCRYPTION_KEY={key}\n"
        env.write_text(text)
        print("Generated TOKEN_ENCRYPTION_KEY and saved it to .env")
    flow = InstalledAppFlow.from_client_secrets_file(s.google_client_secret_file, SCOPES)
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    write_secret(s.google_token_file, creds.to_json(), key)
    print(f"Done. Encrypted token saved to {s.google_token_file}")


if __name__ == "__main__":
    main()
