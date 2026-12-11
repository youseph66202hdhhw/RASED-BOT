
import os
import requests
import json
from pathlib import Path

TOKEN = os.environ["BOT_TOKEN"].strip()
CHAT_ID = os.environ["CHAT_ID"].strip()

accounts = [
    x.strip().lstrip("@")
    for x in Path("accounts.txt").read_text().splitlines()
    if x.strip()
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
    try:
        response = requests.get(
            f"https://www.instagram.com/{username}/",
            headers={
                "User-Agent": "Mozilla/5.0",
                "Accept-Language": "en-US,en;q=0.9"
            },
            timeout=20
        )

        page = response.text.lower()

        print("-------------------------")
        print("Username:", username)
        print("HTTP Status:", response.status_code)
        print("Final URL:", response.url)
        print("Page length:", len(response.text))

        if response.status_code in (403, 429):
            current = "unknown"
            print("Reason: Instagram blocked or limited the request")

        elif response.status_code == 404:
            current = "unknown"
            print("Reason: 404 response; account status not confirmed")

        elif (
            response.status_code == 200
            and f'"username":"{username.lower()}"' in page
        ):
            current = "active"
            print("Reason: Username found in page")

        else:
            current = "unknown"
            print("Reason: Could not confirm account status")

        previous = old.get(username)

        if previous == "inactive" and current == "active":
            notify(f"🔔 راصد: احتمال رجوع حساب @{username}!")

        new[username] = current
        print("Result:", current)

    except requests.RequestException as error:
        new[username] = "unknown"
        print("Request error:", str(error))

status_file.write_text(json.dumps(new, indent=2))
print("-------------------------")
print("Monitoring check completed.")
