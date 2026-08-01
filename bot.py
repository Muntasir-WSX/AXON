import telebot
import requests
import threading
import time
import vector  

BOT_TOKEN = "8741064489:AAH1AgpV2RYcAG7F5OJdFXAVYHgqeWqbf_Y"
bot = telebot.TeleBot(BOT_TOKEN)

@bot.message_handler(commands=['start', 'new'])
def send_welcome(message):
    bot.reply_to(message, "✅ Axon Student Assistant is ready! How can I help you today?\n(আপনি বাংলা বা ইংরেজিতে যেকোনো প্রশ্ন করতে পারেন)")
@bot.message_handler(func=lambda message: "min por" in message.text.lower() or "মিনিট পর" in message.text)
def set_timer(message):
    try:
        bot.reply_to(message, "⏳ ঠিক আছে, ৫ মিনিট কাউন্ট শুরু হলো! নির্দিষ্ট সময় পর আমি আপনাকে নক দিচ্ছি।")
        
        def send_reminder():
            time.sleep(300) 
            bot.send_message(message.chat.id, "⏰ হ্যালো! আপনার ৫ মিনিটের সময় শেষ। এখন বলুন কীভাবে সাহায্য করতে পারি?")
        t = threading.Thread(target=send_reminder)
        t.start()
        
    except Exception as e:
        bot.reply_to(message, "দুঃখিত, টাইমার সেট করতে সমস্যা হয়েছে।")
@bot.message_handler(func=lambda message: True)
def chat_with_ollama(message):
    user_query = message.text
    relevant_context = vector.search_data(user_query)
    prompt = f"Context from database:\n{relevant_context}\n\nUser Question: {user_query}"
    
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "axon-agent", 
        "prompt": prompt, 
        "stream": False
    }
    
    try:
        response = requests.post(url, json=payload, timeout=60).json()
        bot_reply = response.get("response", "Error getting response.")
        bot.reply_to(message, bot_reply)
    except Exception as e:
        bot.reply_to(message, "Could not connect to Ollama server. Make sure Ollama is running.")

print("🚀 Axon Agent Bot is Running successfully...")
bot.infinity_polling()