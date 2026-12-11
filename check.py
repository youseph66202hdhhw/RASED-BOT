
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
old = json.loads(status_file.read_text()) if status_file.exists() else {}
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
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20
        )

        page = response.text.lower()

        if response.status_code == 404 or "sorry, this page isn't available" in page:
            current = "inactive"
        elif response.status_code == 200 and f'"username":"{username.lower()}"' in page:
            current = "active"
        else:
            current = "unknown"

        previous = old.get(username)

        if previous == "inactive" and current == "active":
            notify(f"🔔 راصد: احتمال رجوع حساب @{username}!")

        new[username] = current
        print(f"@{username}: {current}")

    except requests.RequestException as error:
        new[username] = "unknown"
        print(f"@{username}: تعذر الفحص - {error}")

status_file.write_text(json.dumps(new, indent=2))

 
