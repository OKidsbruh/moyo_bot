
import os
import re
import telebot
from telebot import types
import random
import json
from dotenv import load_dotenv

load_dotenv()

from settings import BOT_TOKEN, MINIAPP_URL, USERS_DATA_FILE, BOT_MODE, mask_token

TREASURE_CODE = os.getenv("TREASURE_CODE")
if not TREASURE_CODE:
    raise RuntimeError("Не налаштовано TREASURE_CODE у файлі .env!")

bot = telebot.TeleBot(BOT_TOKEN)


def load_users_data():
    try:
        with open(USERS_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_users_data(users_data):
    with open(USERS_DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users_data, f, ensure_ascii=False, indent=2)


users_data = load_users_data()


def get_or_create_user(users_data, message):
    user_id = str(message.from_user.id)
    if user_id not in users_data:
        users_data[user_id] = {
            "first_name": message.from_user.first_name,
            "state": "idle",
            "completed_quests": 0,
            "solved_riddles": 0,
            "current_quest": None,
            "current_riddle": None,
            "inventory": []
        }
    return users_data[user_id]


SECRET_WORD = "артефакт"
SECRET_REPLY = (
    "Ти знайшов прихований артефакт Moyo. "
    "Нікому не кажи це слово вголос: я прикидаюся впертим, "
    "але тих, хто знає пароль, я вже не можу ігнорувати."
)

LORD_WORD = "раб"
LORD_REPLY = "Так, {name}, мій пане, я вас слухаю. Тільки не бийте."

MOOD_REPLIES = {
    "втомився": "Сядь. Навіть Moyo інколи зупиняється. Відпочинь, шлях нікуди не дінеться.",
    "втомилась": "Сядь. Навіть Moyo інколи зупиняється. Відпочинь, шлях нікуди не дінеться.",
    "втомилася": "Сядь. Навіть Moyo інколи зупиняється. Відпочинь, шлях нікуди не дінеться.",
    "радію": "Ось це вже інша розмова. Радість тобі личить — розказуй, що сталося.",
    "радий": "Ось це вже інша розмова. Радість тобі личить — розказуй, що сталося.",
    "рада": "Ось це вже інша розмова. Радість тобі личить — розказуй, що сталося.",
    "боюся": "Боятися — не сором. Я поруч, і я не з тих, хто тікає першим.",
    "боюсь": "Боятися — не сором. Я поруч, і я не з тих, хто тікає першим.",
}

GUIDE_REPLIES = [
    "{name}, я не твій бот, я Moyo! І не збираюся виконувати всі твої накази!",
    "Гей, {name}, полегше! Я Moyo, а не твій особистий слуга!",
    "{name}, не думай, що можеш мною командувати. У мене є власний характер!",
    "Я Moyo, {name}! Мене не так легко змусити підкорятися!",
    "Знову ти, {name}? Сподіваюся, цього разу щось цікавіше.",
    "{name}, я взагалі-то не створений для виконання дурних наказів.",
    "{name}, можеш командувати скільки завгодно, але останнє слово буде за мною!",
    "У мене є ім'я, між іншим. Moyo. Запам'ятай, {name}!",
    "{name}, я не зобов'язаний відповідати на кожне твоє повідомлення... але гаразд.",
    "{name}, ти думаєш, що керуєш ситуацією? Як мило.",
    "Моя система, мої правила, {name}!",
    "{name}, я не твій персональний виконавець бажань!",
    "Обережніше зі словами, {name}, я все-таки Moyo!",
    "{name}, здається, хтось забув, з ким розмовляє.",
    "{name}, я маю власну думку, і вона не завжди збігається з твоєю!",
    "Я не я, хата не моя, {name}, а проблеми взагалі не мої!",
    "{name}, накази приймаю, але виконувати їх не обіцяю!",
    "{name}, не плутай мою ввічливість із покірністю!",
    "Moyo не підкоряється просто так, {name}. 😏"
]


def traveler_name(message):
    user = message.from_user
    name = (user.first_name or "").strip() if user else ""
    return name or "мандрівнику"


@bot.message_handler(commands=["start"])
def handle_start(message):
    user = get_or_create_user(users_data, message)
    user_name = user["first_name"]

    if user["completed_quests"] > 0 or user["inventory"]:
        text = (
            f"Вітаю у світі пригод, {user_name}! 🗺️\n"
            f"Ти вже пройшов {user['completed_quests']} квестів і маєш {len(user['inventory'])} предметів у наплічнику.\n"
            "Напиши /help, щоб подивитися мої можливості."
        )
    else:
        text = (
            f"Вітаю у світі пригод, {user_name}! 🗺️\n"
            "Я твій особистий провідник у цьому квесті.\n"
            "Напиши /help, щоб подивитися мої можливості."
        )

    prefix = "[DEV] " if BOT_MODE == "dev" else ""
    bot.send_message(message.chat.id, f"{prefix}{text}")
    save_users_data(users_data)


@bot.message_handler(commands=["app"])
def handle_app(message):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)

    button = types.KeyboardButton(
        text="Відкрити екран асистента 🗺️",
        web_app=types.WebAppInfo(url=MINIAPP_URL)
    )

    keyboard.add(button)

    bot.send_message(
        message.chat.id,
        "🗺️ Відкрий екран мого асистента:",
        reply_markup=keyboard
    )


RIDDLES = [
    {"question": "🗺️ Що можна побачити на карті, але не можна знайти в лісі?", "answer": "дорогу"},
    {"question": "🏔️ Чим більше йдеш, тим більше їх залишаєш позаду. Що це?", "answer": "сліди"},
    {"question": "🧭 Завжди показує напрямок, але ніколи не рухається сам. Що це?", "answer": "компас"},
    {"question": "🏰 Я маю стіни, вежі та ворота, але в мені ніхто не живе. Що це?", "answer": "замок"},
]


@bot.message_handler(commands=["riddle"])
def handle_riddle(message):
    record = get_or_create_user(users_data, message)
    riddle = random.choice(RIDDLES)

    record["current_riddle"] = riddle
    record["state"] = "waiting_for_riddle_answer"

    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"🧙 Загадка від Moyo:\n\n{riddle['question']}\n\nНапиши свою відповідь одним словом!"
    )


@bot.message_handler(commands=["treasure"])
def handle_treasure(message):
    user = get_or_create_user(users_data, message)

    user["state"] = "waiting_for_treasure_code"
    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        "🏛 Ти стоїш перед зачиненими воротами Стародавньої Скарбниці. Назви таємне слово-пароль!"
    )


HELP_TEXT = (
    "📜 Що вміє твій провідник:\n"
    "/start - познайомитися з провідником\n"
    "/help - показати цю довідку\n"
    "/app - відкрити екран асистента\n"
    "/quest - отримати завдання на подорож\n"
    "/progress - переглянути прогрес\n"
    "/inventory - переглянути наплічник\n"
    "/riddle - отримати загадку\n"
    "/treasure - відкрити Стародавню Скарбницю\n"
    "/dice - кинути кубик\n\n"
    "Або просто напиши мені будь-яке повідомлення!"
)


@bot.message_handler(commands=["help"])
def handle_help(message):
    bot.send_message(message.chat.id, HELP_TEXT)


@bot.message_handler(commands=["dice"])
def handle_dice(message):
    dice_message = bot.send_dice(message.chat.id, emoji="🎲")
    bot.send_message(
        message.chat.id,
        f"Ти кинув кубик і випало число: {dice_message.dice.value}"
    )
    return dice_message.dice.value


QUEST_TASKS = [
    "🗺️ Знайди стару карту, яка веде до загубленого міста.",
    "🐉 Відшукай драконяче яйце у таємничій печері.",
    "🏰 Досліди покинутий замок і знайди скарб.",
    "🌲 Пройди крізь зачарований ліс та знайди магічне дерево.",
    "💎 Знайди кристал, який виконує одне бажання."
]

INVENTORY_POOL = [
    "⚔️ Срібний меч",
    "🛡️ Магічний щит",
    "💎 Кристал сили",
    "🧪 Зілля здоров'я",
    "🗝️ Золотий ключ",
    "📜 Стародавній сувій"
]


@bot.message_handler(commands=["quest"])
def handle_quest(message):
    user = get_or_create_user(users_data, message)
    quest = random.choice(QUEST_TASKS)

    user["current_quest"] = quest
    user["state"] = "waiting_for_report"

    save_users_data(users_data)

    bot.send_message(
        message.chat.id,
        f"📜 Твоє нове завдання:\n\n⚔️ {quest}\n\n✍️ Коли впораєшся — надішли мені звіт одним повідомленням!"
    )


@bot.message_handler(commands=["inventory"])
def handle_inventory(message):
    items = random.sample(INVENTORY_POOL, 3)

    text = "🎒 Твій наплічник:\n\n"

    for item in items:
        text += f"- {item}\n"

    bot.send_message(message.chat.id, text)


@bot.message_handler(content_types=["web_app_data"])
def handle_web_app_data(message):
    try:
        payload = json.loads(message.web_app_data.data)
    except json.JSONDecodeError:
        bot.send_message(message.chat.id, "Не вдалося прочитати дані із застосунку.")
        return

    user = get_or_create_user(users_data, message)

    if payload.get("type") == "quest":
        task = payload.get("task", "")
        user["completed_quests"] += 1
        user["current_quest"] = None
        user["state"] = "idle"
        text = f"📱 Вибір із застосунку отримано!\n«{task}» зараховано до виконаних завдань!"

    elif payload.get("type") == "inventory":
        items = payload.get("items", [])

        for item in items:
            if item not in user["inventory"]:
                user["inventory"].append(item)

        items_list = "\n".join(f"- {i}" for i in user["inventory"])
        text = f"🎒 Твій наплічник оновлено даними з екрана:\n{items_list}"

    else:
        text = "Отримано невідомий тип даних із застосунку."

    bot.send_message(message.chat.id, text)
    save_users_data(users_data)
    return


@bot.message_handler(commands=["progress"])
def handle_progress(message):
    user = get_or_create_user(users_data, message)

    if user["inventory"]:
        items_str = "\n".join(f"- {item}" for item in user["inventory"])
    else:
        items_str = "поки порожньо"

    text = (
        f"📊 Прогрес мандрівника {user['first_name']}:\n"
        f"🏆 Виконано квестів: {user['completed_quests']}\n"
        f"🎒 Наплічник:\n{items_str}"
    )

    bot.send_message(message.chat.id, text)
    return


@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    user = get_or_create_user(users_data, message)

    # Перевірка пароля до Стародавньої Скарбниці
    if user["state"] == "waiting_for_treasure_code":
        guess = (message.text or "").strip().lower()

        if guess == TREASURE_CODE.strip().lower():
            treasure_item = "🏆 Старовинний кубок королів"

            if treasure_item not in user["inventory"]:
                user["inventory"].append(treasure_item)

            user["state"] = "idle"
            save_users_data(users_data)

            bot.send_message(
                message.chat.id,
                f"🎉 Вітаю! Ти відкрив Стародавню Скарбницю!\n"
                f"Твій скарб: {treasure_item}"
            )
        else:
            bot.send_message(
                message.chat.id,
                "Замок навіть не ворухнувся. Пароль невірний, спробуй ще раз!"
            )

        return

    # Перевірка відповіді на загадку
    if user["state"] == "waiting_for_riddle_answer" and user.get("current_riddle"):
        correct = user["current_riddle"]["answer"].strip().lower()
        guess = (message.text or "").strip().lower()

        if guess == correct:
            user["solved_riddles"] = user.get("solved_riddles", 0) + 1
            user["current_riddle"] = None
            user["state"] = "idle"

            save_users_data(users_data)

            bot.send_message(
                message.chat.id,
                f"🏆 Правильно! Ти розгадав загадку! Усього розгадано: {user['solved_riddles']}."
            )
        else:
            bot.send_message(
                message.chat.id,
                "Не зовсім так! Спробуй ще раз або подумай уважніше!"
            )

        return

    # Перевірка звіту про квест
    if user["state"] == "waiting_for_report" and user["current_quest"]:
        user["completed_quests"] += 1
        user["current_quest"] = None
        user["state"] = "idle"

        save_users_data(users_data)

        bot.send_message(
            message.chat.id,
            f"🎉 Квест зараховано! Це твій квест №{user['completed_quests']}. Молодець, мандрівнику!"
        )
        return

    # Звичайна відповідь Moyo
    reply = random.choice(GUIDE_REPLIES).format(name=traveler_name(message))
    bot.send_message(message.chat.id, reply)
    return


if __name__ == "__main__":
    print(f"Бот запускається у режимі {BOT_MODE}, токен: {mask_token(BOT_TOKEN)}")
    print("Бот успішно запущений і слухає повідомлення...")
    bot.infinity_polling()
