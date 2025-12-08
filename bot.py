# bot.py
import telebot
import csv
import os
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

# ========== ВАЖНО: вставь сюда свой токен и свой telegram numeric id ==========
TOKEN = "ВАШ_TOKEN_ОТ_BOTFATHER"
ADMIN_ID = 123456789  # <- замените на ваш user_id (число)

# Информация магазина
KASPI_NUMBER = "4146 2130 2092 5190"
PRODUCTS = [
    {"id": "waka_sopro", "title": "Waka soPro 10,000💨", "price": "Уточняется"}
]

bot = telebot.TeleBot(TOKEN)

ORDERS_FILE = "orders.csv"

# Убедимся, что файл существует и добавим заголовки если нужно
if not os.path.exists(ORDERS_FILE):
    with open(ORDERS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "user_id", "username", "name", "product_id", "product_title", "kaspi_number", "timestamp", "photo_file_id"])

# Временное хранилище состояний пользователей
state = {}  # chat_id -> {step, name, product}

def products_keyboard():
    kb = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for p in PRODUCTS:
        kb.add(KeyboardButton(p["title"]))
    return kb

@bot.message_handler(commands=['start'])
def cmd_start(msg):
    chat_id = msg.chat.id
    state[chat_id] = {"step": "ask_name"}
    bot.send_message(chat_id, "Салем! Для оформления заказа напиши, пожалуйста, своё имя:")

@bot.message_handler(func=lambda m: m.chat.id in state and state[m.chat.id]["step"] == "ask_name")
def handle_name(msg):
    chat_id = msg.chat.id
    state[chat_id]["name"] = msg.text.strip()
    state[chat_id]["step"] = "choose_product"
    bot.send_message(chat_id, f"Приятно познакомиться, {state[chat_id]['name']}!\nВыбери товар:", reply_markup=products_keyboard())

@bot.message_handler(func=lambda m: m.chat.id in state and state[m.chat.id]["step"] == "choose_product")
def handle_product(msg):
    chat_id = msg.chat.id
    text = msg.text.strip()
    # Найдём товар по title
    found = None
    for p in PRODUCTS:
        if p["title"] == text:
            found = p
            break

    if not found:
        bot.send_message(chat_id, "Не понял товар. Выбери, пожалуйста, из списка.", reply_markup=products_keyboard())
        return

    state[chat_id]["product"] = found
    state[chat_id]["step"] = "wait_for_check"

    bot.send_message(chat_id,
                     f"Отлично — {found['title']}.\n\nОплати переводом на Kaspi Gold по номеру:\n\n{KASPI_NUMBER}\n\nПосле оплаты пришли сюда фото чека (или скрин с переводом).",
                     reply_markup=None)

@bot.message_handler(content_types=['photo'])
def handle_photo(msg):
    chat_id = msg.chat.id
    if chat_id not in state or state[chat_id].get("step") != "wait_for_check":
        bot.send_message(chat_id, "Пожалуйста, начни заказ с /start")
        return

    # Берём последний (максимальное качество)
    photo = msg.photo[-1]
    file_id = photo.file_id

    user = msg.from_user
    order_id = f"{chat_id}_{msg.message_id}"
    product = state[chat_id]["product"]

    # Сохраним в CSV
    with open(ORDERS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([order_id, chat_id, getattr(user, "username", ""), state[chat_id]["name"],
                         product["id"], product["title"], KASPI_NUMBER, msg.date, file_id])

    # Отправим админу фото с подписью
    caption = (
        f"📦 *Новый заказ*\n\n"
        f"👤 Имя: {state[chat_id]['name']}\n"
        f"👥 Telegram: @{getattr(user, 'username', '')} (id: {chat_id})\n"
        f"🛒 Товар: {product['title']}\n"
        f"💳 Kaspi: {KASPI_NUMBER}\n"
        f"🆔 OrderID: {order_id}"
    )

    try:
        bot.send_photo(ADMIN_ID, file_id, caption=caption, parse_mode="Markdown")
    except Exception as e:
        # Если не получилось отправить админу, уведомим пользователя и сохраним ошибку
        bot.send_message(chat_id, "Произошла ошибка при отправке заказа администратору. Попробуй позже.")
        print("Error sending to admin:", e)
        return

    bot.send_message(chat_id, "Спасибо! Чек получен — мы скоро подтвердим заказ. ✅")
    # Очистим состояние
    del state[chat_id]

@bot.message_handler(func=lambda m: True)
def fallback(msg):
    chat_id = msg.chat.id
    if chat_id in state:
        step = state[chat_id].get("step")
        if step == "ask_name":
            bot.send_message(chat_id, "Напиши, пожалуйста, своё имя:")
        elif step == "choose_product":
            bot.send_message(chat_id, "Выбери товар из списка:", reply_markup=products_keyboard())
        elif step == "wait_for_check":
            bot.send_message(chat_id, "Жду фото чека. Пришли, пожалуйста, фото или скрин перевода.")
        else:
            bot.send_message(chat_id, "Напиши /start для начала заказа.")
    else:
        bot.send_message(chat_id, "Напиши /start для оформления заказа.")

if __name__ == "__main__":
    print("Bot started...")
    bot.infinity_polling(none_stop=True)
  8571602914:AAGqc2LnfO4gTGjS7YKlJrT-WkKzlMbpOj4
1231878845
  
