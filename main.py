import telebot
import requests
from telebot import types

# --- 🔑 CONFIGURATION ---
# የራስህን መረጃዎች እዚህ ተካ
BOT_TOKEN = '8363996272:AAG3auWiyGWtYMGI3Kcji3_u90V9N2S3z_g' 
GEMINI_KEY = '‎AIzaSyAjtEuNLxNSmI_VRmdzAaSbxhMMGd5QOtw' 
GROUP_LINK = 'https://t.me/ArtificialIntelligenceethio'

bot = telebot.TeleBot(BOT_TOKEN)
user_usage = {}

# Gemini ን በቀጥታ በ API የምንጠራበት ተግባር
def get_gemini_response(prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_KEY}"
    headers = {'Content-Type': 'application/json'}
    data = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    response = requests.post(url, headers=headers, json=data)
    # ምላሹን ማውጣት
    try:
        return response.json()['candidates'][0]['content']['parts'][0]['text']
    except:
        return "⚠️ ይቅርታ፣ Gemini መልስ መስጠት አልቻለም። Key-ህን ወይም ኢንተርኔትህን ቼክ አድርግ።"

@bot.message_handler(commands=['start'])
def welcome(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("❓ Ask Question 💡", "🎨 Generate Image 🖼️")
    markup.add("💳 My Status 📊")
    
    msg = (
        "👋 **Welcome to @Aieyubot!**\n\n"
        "እኔን በመጠቀም ጥያቄ መጠየቅና ምስሎችን መስራት ትችላለህ።\n"
        "🎁 ለጊዜው **3 ነፃ ክሬዲት** አለህ።"
    )
    bot.reply_to(message, msg, reply_markup=markup, parse_mode='Markdown')

@bot.message_handler(func=lambda m: True)
def handle_msg(message):
    uid = message.from_user.id
    if uid not in user_usage: user_usage[uid] = 0

    if message.text == "💳 My Status 📊":
        bot.reply_to(message, f"📊 የጥቅም ላይ ውሎ: {user_usage[uid]}/3\nለተጨማሪ ወደ ግሩፓችን ይቀላቀሉ!")
        return

    # ገደብ ቼክ ማድረግ
    if user_usage[uid] >= 3:
        btn = types.InlineKeyboardMarkup()
        btn.add(types.InlineKeyboardButton("🚀 Join Group for Premium", url=GROUP_LINK))
        bot.send_message(message.chat.id, "❌ **ነፃ ገደብህ አልቋል!**\n\nቀጥሎ ለመጠቀም እባክህ ግሩፓችንን ተቀላቀል!", reply_markup=btn, parse_mode='Markdown')
        return

    if message.text == "❓ Ask Question 💡":
        bot.reply_to(message, "ጥያቄህን ጻፍልኝ... ✍️")
        bot.register_next_step_handler(message, lambda m: process_step(m, "text"))
    elif message.text == "🎨 Generate Image 🖼️":
        bot.reply_to(message, "ምን አይነት ምስል ልሳልልህ? 🎨")
        bot.register_next_step_handler(message, lambda m: process_step(m, "image"))

def process_step(message, mode):
    uid = message.from_user.id
    try:
        if mode == "text":
            bot.send_chat_action(message.chat.id, 'typing')
            ans = get_gemini_response(message.text)
            bot.reply_to(message, f"🤖 **AI:**\n\n{ans}")
        else:
            bot.send_chat_action(message.chat.id, 'upload_photo')
            img_url = f"https://pollinations.ai/p/{message.text.replace(' ', '_')}?width=1024&height=1024&seed=123"
            bot.send_photo(message.chat.id, img_url, caption="✨ በ @Aieyubot የተሰራ")
        
        user_usage[uid] += 1
    except:
        bot.reply_to(message, "⚠️ ስህተት ተፈጥሯል። ቆይተው ይሞክሩ።")

print("🤖 @Aieyubot ስራ ጀምሯል...")
bot.polling()
