from flask import Flask
import os
import time
import threading
import requests
import telebot

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("BOT_TOKEN is missing")

bot = telebot.TeleBot(TOKEN)

accounts = {}
last_status = {}

def check_account(username):
    url = f"https://www.instagram.com/{username}/"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(
            url, headers=headers, timeout=15
        )
        if response.status_code == 200:
            return "active"
        if response.status_code == 404:
            return "inactive"
    except requests.RequestException:
        return "unknown"

    return "unknown"

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(
        message,
        "هلا بيك بـ RASED 🔍\n"
        "إضافة حساب: /add username\n"
        "عرض الحسابات: /list\n"
        "حذف حساب: /remove username"
    )

@bot.message_handler(commands=["add"])
def add(message):
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "اكتب: /add username")
        return

    username = parts[1].lstrip("@")
    accounts[username] = message.chat.id
    last_status.pop(username, None)
    bot.reply_to(message, f"تمت إضافة @{username}")

@bot.message_handler(commands=["list"])
def show_list(message):
    if not accounts:
        bot.reply_to(message, "ماكو حسابات مضافة.")
        return

    bot.reply_to(
        message,
        "\n".join("@" + name for name in accounts)
    )

@bot.message_handler(commands=["remove"])
def remove(message):
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "اكتب: /remove username")
        return

    username = parts[1].lstrip("@")
    accounts.pop(username, None)
    last_status.pop(username, None)
    bot.reply_to(message, f"تم حذف @{username}")

def monitor():
    while True:
        for username, chat_id in list(accounts.items()):
            status = check_account(username)
            previous = last_status.get(username)

            if status != "unknown":
                if previous == "inactive" and status == "active":
                    bot.send_message(
                        chat_id,
                        f"🔔 احتمال رجوع الحساب @{username}!"
                    )
                last_status[username] = status

            time.sleep(1)

        time.sleep(60)
        app = Flask(__name__)

@app.route("/")
def home():
    return "RASED BOT is running!"

def run_bot():
    bot.infinity_polling()

threading.Thread(target=monitor, daemon=True).start()
threading.Thread(target=run_bot, daemon=True).start()

app.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 10000))
)

