import requests
from bs4 import BeautifulSoup
import time
import telebot # لازم تسطبها: pip install pyTelegramBotAPI
import threading

# --- البيانات الأساسية ---
TOKEN = "8804041565:AAGEtFjEP_lBvnrH5xyh55FafIUwUdfI5Kg"
CHAT_ID = "@Abdo_Jobs"
bot = telebot.TeleBot(TOKEN)

KEYWORDS = [
    "Fire Alarm", "CCTV", "Access Control", "Light Current Engineer",
    "ELV Engineer", "Electrical Technical Office Engineer",
    "Electrical Presales Engineer", "ELV Site Engineer",
    "Electrical Sales Engineer", "Electrical Pre-Sales Engineer"
]

# --- 1. وظيفة قاعدة البيانات البسيطة ---
def load_sent_jobs():
    try:
        with open("jobs_log.txt", "r") as f:
            return set(f.read().splitlines())
    except FileNotFoundError:
        return set()

def save_job(link):
    with open("jobs_log.txt", "a") as f:
        f.write(link + "\n")

sent_jobs = load_sent_jobs()

# --- 2. وظيفة البحث في المصادر (Wuzzuf, LinkedIn, Indeed) ---
def search_jobs(keyword):
    jobs = []
    # البحث في Wuzzuf
    url = f"https://wuzzuf.net/search/jobs/?q={keyword.replace(' ', '%20')}&sort=newest"
    try:
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        cards = soup.find_all('div', class_='css-pkvp4z')
        for card in cards[:5]:
            t_tag = card.find('a', class_='css-164be37')
            link = "https://wuzzuf.net" + t_tag['href']
            jobs.append({'title': t_tag.text.strip(), 'link': link, 'source': 'Wuzzuf'})
    except: pass
    
    # هنا ممكن نطور بحث LinkedIn و Indeed لاحقاً بمكتبة Selenium للتعامل مع الحماية
    return jobs

# --- 3. تشغيل البحث الآلي (كل ساعة) ---
def auto_search():
    while True:
        print("🔄 فحص آلي دوري...")
        for word in KEYWORDS:
            found = search_jobs(word)
            for job in found:
                if job['link'] not in sent_jobs:
                    msg = f"🆕 {job['source']}:\n📌 {job['title']}\n🔗 {job['link']}"
                    bot.send_message(CHAT_ID, msg)
                    sent_jobs.add(job['link'])
                    save_job(job['link'])
        time.sleep(3600)

# --- 4. التفاعل مع رسايلك (لو بعتله كلمة) ---
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_query = message.text
    bot.reply_to(message, f"🔍 جاري البحث فوراً عن أحدث وظائف لـ {user_query} في مصر...")
    results = search_jobs(user_query)
    if results:
        for job in results[:3]:
            bot.send_message(message.chat.id, f"✅ لقيت ده:\n📌 {job['title']}\n🔗 {job['link']}")
    else:
        bot.send_message(message.chat.id, "أسف يا هندسة ملقتش حاجة لسه نازلة.")

# --- تشغيل البوت في مسارين (البحث الآلي + الرد على الرسايل) ---
if __name__ == "__main__":
    # تشغيل البحث الآلي في الخلفية
    t = threading.Thread(target=auto_search)
    t.start()
    
    # تشغيل استقبال الرسايل
    print("🚀 البوت شغال وبيقدر يرد عليك دلوقتي...")
    bot.polling(none_stop=True)