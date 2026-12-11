
import os
import json
import requests
from pathlib import Path
from urllib.parse import urlparse

TOKEN = os.environ["BOT_TOKEN"].strip()
CHAT_ID = os.environ["CHAT_ID"].strip()

accounts = [
    line.strip().lstrip("@")
    for line in Path("accounts.txt").read_text().splitlines()
    if line.strip()
]

status_file = Path("status.json")

try:
    old = json.loads(status_file.read_text()) if status_file.exists() else {}
except (json.JSONDecodeError, OSError):
    old = {}

new = {}

def notify(message):
    response = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": message},
        timeout=20
    )
    response.raise_for_status()

for username in accounts:
    current = "UNKNOWN"

    try:
        response = requests.get(
            f"https://www.instagram.com/{username}/",
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept-Language": "en-US,en;q=0.9"
            },
            allow_redirects=True,
            timeout=20
        )

        final_path = urlparse(response.url).path.lower()
        page = response.text.lower()

        login_redirect = (
            "/accounts/login" in final_path
            or "/login" in final_path
        )

        username_found = (
            f'"username":"{username.lower()}"' in page
        )

        if response.status_code == 200 and not login_redirect and username_found:
            current = "EXISTS"

        else:
            current = "UNKNOWN"

        print(f"@{username}: {current}")
        print("HTTP:", response.status_code)
        print("URL:", response.url)

        previous = old.get(username)

        if current == "EXISTS" and previous != "EXISTS":
            notify(f"🟢 راصد: ظهر دليل على وجود الحساب @{username}")

    except requests.RequestException as error:
        current = "UNKNOWN"
        print(f"@{username}: UNKNOWN - {error}")

    new[username] = current

status_file.write_text(json.dumps(new, indent=2))

print("Monitoring completed.")
