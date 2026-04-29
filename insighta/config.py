import json
import os
from pathlib import Path

CREDENTIALS_FILE = Path.home() / ".insighta" / "credentials.json"
BASE_URL = os.environ.get("INSIGHTA_API_URL", "https://hng-project-3-backend-production.up.railway.app")

def save_credentials(access_token: str, refresh_token: str, username: str):
    CREDENTIALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CREDENTIALS_FILE, "w") as f:
        json.dump({
            "access_token": access_token,
            "refresh_token": refresh_token,
            "username": username
        }, f)


def load_credentials() -> dict | None:
    if not CREDENTIALS_FILE.exists():
        return None
    with open(CREDENTIALS_FILE, "r") as f:
        return json.load(f)


def clear_credentials():
    if CREDENTIALS_FILE.exists():
        CREDENTIALS_FILE.unlink()