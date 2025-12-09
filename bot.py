import telebot
from telebot import types

TOKEN = "8571602914:AAGqc2LnfO4gTGjS7YKlJrT-WkKzlMbpOj4"
ADMIN_ID = "1231878845"  # Куда будет приходить заказ

bot = telebot.TeleBot(TOKEN)

KASPI = "Kaspi Gold: 4146 2130 2092 5190"
PRODUCT = "Waka soPro 10,000 💨"

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn = types.KeyboardButton("🛒 Заказать")
    markup.add(btn)
    bot.send_message(message.chat.id,
                     f"Привет! Выберите товар:\n\n{PRODUCT}",
                     reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "🛒 Заказать")
def order(message):
    bot.send_message(message.chat.id,
                     f"Отлично! Оплатите товар.\n\n{KASPI}\n\nПосле оплаты отправьте *фото чека*.",
                     parse_mode="Markdown")

@bot.message_handler(content_types=['photo'])
def get_receipt(message):
    bot.send_message(message.chat.id, "Теперь отправьте ваш адрес.")
    bot.register_next_step_handler(message, get_address, message.photo[-1].file_id)

def get_address(message, photo_id):
    address = message.text
    bot.send_message(message.chat.id, "Спасибо! Ваш заказ принят. Скоро свяжемся 🙌")

    bot.send_photo(ADMIN_ID, photo_id,
                   caption=f"📦 Новый заказ!\n\nТовар: {PRODUCT}\nАдрес: {address}")

bot.polling(none_stop=True)
  
  
