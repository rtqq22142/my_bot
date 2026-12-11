import json
import os
import random
import urllib.request

import telebot
from dotenv import load_dotenv

# Завантажуємо токен із файлу .env (у коді токен не пишемо)
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise SystemExit("Не знайдено BOT_TOKEN. Створи файл .env за зразком .env.example")

bot = telebot.TeleBot(TOKEN)

# Відповіді бота: 5 пунктів прямо в коді
PLANETS = {
    "Меркурій": "Найближча до Сонця планета Сонячної системи.",
    "Венера": "Найгарячіша планета Сонячної системи.",
    "Земля": "Єдина відома нам планета, де є життя.",
    "Марс": "Його називають червоною планетою через оксид заліза на поверхні.",
    "Юпітер": "Найбільша планета Сонячної системи.",
}

ISS_URL = "http://api.open-notify.org/iss-now.json"
ASTROS_URL = "http://api.open-notify.org/astros.json"


def get_json(url):
    # Отримуємо дані з відкритого API; за помилки повертаємо None
    try:
        with urllib.request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception:
        return None


@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привіт! Я «Космічний довідник».\n"
        "Напиши /menu, щоб побачити команди.",
    )


@bot.message_handler(commands=["help", "menu"])
def menu(message):
    bot.send_message(
        message.chat.id,
        "Команди:\n"
        "/start — привітання\n"
        "/menu або /help — це меню\n"
        "/planet — факт про випадкову планету\n"
        "/planet Марс — факт про вибрану планету\n"
        "/iss — де зараз МКС\n"
        "/people — скільки людей зараз у космосі",
    )


@bot.message_handler(commands=["planet"])
def planet(message):
    parts = message.text.split(maxsplit=1)
    if len(parts) == 2:
        name = parts[1].strip().capitalize()
    else:
        name = random.choice(list(PLANETS))

    if name in PLANETS:
        bot.send_message(message.chat.id, f"{name}: {PLANETS[name]}")
    else:
        bot.send_message(
            message.chat.id,
            "Не знаю такої планети. Спробуй: " + ", ".join(PLANETS),
        )


@bot.message_handler(commands=["iss"])
def iss(message):
    data = get_json(ISS_URL)
    if not data or "iss_position" not in data:
        bot.send_message(message.chat.id, "Не вдалося отримати дані. Спробуй пізніше.")
        return
    lat = data["iss_position"]["latitude"]
    lon = data["iss_position"]["longitude"]
    bot.send_message(
        message.chat.id,
        f"МКС зараз над точкою:\nширота {lat}, довгота {lon}",
    )
    bot.send_location(message.chat.id, float(lat), float(lon))


@bot.message_handler(commands=["people"])
def people(message):
    data = get_json(ASTROS_URL)
    if not data or "number" not in data:
        bot.send_message(message.chat.id, "Не вдалося отримати дані. Спробуй пізніше.")
        return
    # Імена людей не показуємо, лише кількість
    bot.send_message(message.chat.id, f"Зараз у космосі людей: {data['number']}")


@bot.message_handler(func=lambda m: True)
def unknown(message):
    bot.send_message(message.chat.id, "Не зрозумів. Напиши /menu.")


print("Бот запущено")
bot.infinity_polling()
