import telebot
from groq import Groq
import os
from flask import Flask, request

app = Flask(__name__)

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

# --- НАСТРОЙКА ВЕБХУКА ---
@app.route('/' + TELEGRAM_TOKEN, methods=['POST'])
def getMessage():
    json_string = request.get_data().decode('utf-8')
    update = telebot.types.Update.de_json(json_string)
    bot.process_new_updates([update])
    return "!", 200

@app.route("/")
def webhook():
    bot.remove_webhook()
    # Твой адрес на Render
    bot.set_webhook(url='https://femboy-bot-0u3q.onrender.com/' + TELEGRAM_TOKEN)
    return "Бот работает!", 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)
