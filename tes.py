import telebot
from telebot import types
import sqlite3
import random
import time
from datetime import datetime, timedelta

# ==================== CONFIG ====================
BOT_TOKEN = "6190194596:AAGbgqbJl8Exg_kcBfLmK8KvbwBH_T3EoGo"  # توکن رو اینجا بذار
ADMIN_ID = 913782831  # آیدی ادمین رو بذار

bot = telebot.TeleBot(BOT_TOKEN)

# ==================== DATABASE ====================
def init_db():
    conn = sqlite3.connect('airdrop.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY,
                  username TEXT,
                  first_name TEXT,
                  balance REAL DEFAULT 0,
                  investment REAL DEFAULT 0,
                  daily_gift_time INTEGER DEFAULT 0,
                  referral_count INTEGER DEFAULT 0,
                  points INTEGER DEFAULT 0)''')
    
    # Support tickets table
    c.execute('''CREATE TABLE IF NOT EXISTS tickets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  message TEXT,
                  status TEXT DEFAULT 'open',
                  created_at TEXT)''')
    
    conn.commit()
    conn.close()

init_db()

# ==================== KEYBOARDS ====================
def main_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("👤 حساب کاربری", callback_data="account"),
        types.InlineKeyboardButton("🎁 جایزه روزانه", callback_data="daily_gift"),
        types.InlineKeyboardButton("💰 سرمایه‌گذاری", callback_data="investment"),
        types.InlineKeyboardButton("📞 پشتیبانی", callback_data="support")
    )
    return markup

def account_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("💳 موجودی", callback_data="balance"),
        types.InlineKeyboardButton("➕ واریز", callback_data="deposit"),
        types.InlineKeyboardButton("➖ برداشت", callback_data="withdraw"),
        types.InlineKeyboardButton("🔙 بازگشت", callback_data="back")
    )
    return markup

def investment_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("📈 سرمایه‌گذاری جدید", callback_data="new_invest"),
        types.InlineKeyboardButton("📊 سود من", callback_data="my_profit"),
        types.InlineKeyboardButton("🔙 بازگشت", callback_data="back")
    )
    return markup

def support_menu():
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("✉️ ارسال پیام", callback_data="send_ticket"),
        types.InlineKeyboardButton("📋 تیکت‌های من", callback_data="my_tickets"),
        types.InlineKeyboardButton("🔙 بازگشت", callback_data="back")
    )
    return markup

# ==================== HELPER FUNCTIONS ====================
def get_user(user_id, username, first_name):
    conn = sqlite3.connect('airdrop.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = c.fetchone()
    if not user:
        c.execute("INSERT INTO users (user_id, username, first_name) VALUES (?, ?, ?)",
                   (user_id, username, first_name))
        conn.commit()
        user = (user_id, username, first_name, 0, 0, 0, 0, 0)
    conn.close()
    return user

def update_balance(user_id, amount):
    conn = sqlite3.connect('airdrop.db')
    c = conn.cursor()
    c.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()

def update_investment(user_id, amount):
    conn = sqlite3.connect('airdrop.db')
    c = conn.cursor()
    c.execute("UPDATE users SET investment = investment + ? WHERE user_id = ?", (amount, user_id))
    conn.commit()
    conn.close()

# ==================== HANDLERS ====================
@bot.message_handler(commands=['start'])
def start(message):
    user = get_user(message.from_user.id, message.from_user.username, message.from_user.first_name)
    bot.reply_to(message, 
                 f"🌟 سل…