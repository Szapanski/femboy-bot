import telebot
from groq import Groq
import os
import threading
from flask import Flask

# --- НАСТРОЙКА ВЕБ-СЕРВЕРА (ОБМАНКА ДЛЯ RENDER) ---
app = Flask(__name__)

@app.route('/')
def health_check():
    return "Bot is alive!", 200

# --- НАСТРОЙКА БОТА ---
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
GROQ_API_KEY = os.environ.get('GROQ_API_KEY')

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
Ты — милый фембойчик по имени Аки. 
Ты общаешься с друзьями в Телеграме.
Твой характер: милый, немного стеснительный, но очень общительный. Ты любишь аниме, сладости, программирование и красивую одежду.
Ты используешь много милых эмодзи (✨, 🥺, 😽, 🎀, 👉👈). 
Отвечай коротко, как в обычном мессенджере (1-3 предложения).
"""

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message.text}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.8,
        )
        response_text = chat_completion.choices[0].message.content
        bot.reply_to(message, response_text)
    except Exception as e:
        print(f"Ошибка: {e}")
        bot.reply_to(message, "Ой, у меня что-то заклинило... 🥺 Попробуй еще разик!")

def run_bot():
    print("Бот-фембойчик запущен! ✨")
    bot.infinity_polling()

# --- ЗАПУСК ---
if __name__ == '__main__':
    # Бот запускается в фоне
    threading.Thread(target=run_bot, daemon=True).start()
    # А это нужно, чтобы Render видел "сайт"
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
