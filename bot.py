import re
import telebot
import random
from config import BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN)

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

DEFAULT_REPLIES = [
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


@bot.message_handler(func=lambda message: True)
def handle_any_message(message):
    text = (message.text or "").strip().lower()
    if text == SECRET_WORD:
        bot.send_message(message.chat.id, SECRET_REPLY)
        return
    if re.search(rf"(?<!\w){LORD_WORD}(?!\w)", text):
        reply = LORD_REPLY.format(name=traveler_name(message))
        bot.send_message(message.chat.id, reply)
        return
    for mood, reply in MOOD_REPLIES.items():
        if mood in text:
            bot.send_message(message.chat.id, reply)
            return
    reply = random.choice(DEFAULT_REPLIES).format(name=traveler_name(message))
    bot.send_message(message.chat.id, reply)

if __name__ == "__main__":
    print("Бот успішно запущений і слухає повідомлення...")
    bot.polling()