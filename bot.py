import telebot
from groq import Groq
import os

# Бот будет искать эти переменные в настройках Render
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
            model="llama3-8b-8192",
            temperature=0.8,
        )
        response_text = chat_completion.choices[0].message.content
        bot.reply_to(message, response_text)
    except Exception as e:
        print(f"Ошибка: {e}")
        bot.reply_to(message, "Ой, у меня что-то заклинило... 🥺 Попробуй еще разик!")

if __name__ == '__main__':
    print("Бот-фембойчик запущен! ✨")
    bot.infinity_polling()
