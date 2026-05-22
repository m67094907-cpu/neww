#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sqlite3
import threading
from flask import Flask, jsonify, request
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# ================= ⚙️ SIZNING MA'LUMOTLARINGIZ =================
BOT_TOKEN = '8771022334:AAFJP94DsiWZpGQYKIlk7eWpeZM-MFN6itQ'  # Bot api tokeningiz
ADMIN_ID = 8744500699                                         # Telegram ID-ingiz (Admin login)
ADMIN_PASS = 'farrux_pass_2026'                              # Admin panel uchun maxfiy parolingiz

# ================= DB =================
def db():
    conn = sqlite3.connect("m.db")
    return conn

def init():
    conn = db()
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, coins INTEGER DEFAULT 0)")
    conn.commit()
    conn.close()

init()

# ================= TELEGRAM BOT =================
async def start(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    conn = db()
    c = conn.cursor()
    c.execute("SELECT coins FROM users WHERE id=?", (uid,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO users(id, coins) VALUES(?,0)", (uid, 0))
        conn.commit()
        coins = 0
    else:
        coins = row[0]
    conn.close()
    
    kb = [[InlineKeyboardButton("🖱️ Click (Bot orqali)", callback_data='bot_click')]]
    await u.message.reply_text(
        f"🪙 **MuxtorovCoin Botiga xush kelibsiz!**\n\n"
        f"Sizning ID: `{uid}`\n"
        f"Hozirgi balans: {coins} coin", 
        reply_markup=InlineKeyboardMarkup(kb), 
        parse_mode='Markdown'
    )

async def bot_click(u: Update, ctx: ContextTypes.DEFAULT_TYPE):
    uid = u.effective_user.id
    conn = db()
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users(id,coins) VALUES(?,0)", (uid,))
    c.execute("UPDATE users SET coins = coins + 1 WHERE id=?", (uid,))
    conn.commit()
    c.execute("SELECT coins FROM users WHERE id=?", (uid,))
    coins = c.fetchone()[0]
    conn.close()
    await u.callback_query.answer(f"✅ +1 Coin! Jami: {coins}", show_alert=0)

def run_bot():
    # Botni ishga tushirish funksiyasi
    b = Application.builder().token(BOT_TOKEN).build()
    b.add_handler(CommandHandler("start", start))
    b.add_handler(CallbackQueryHandler(bot_click, pattern='^bot_click$'))
    b.run_polling()

# ================= FLASK WEB API =================
app = Flask(__name__)

@app.route("/")
def home():
    return "🪙 MuxtorovCoin API & Bot is running!"

# Maxfiy ma'lumotlarni tekshirish yoki xavfsizlik uchun admin yo'lagi
@app.route("/admin_check")
def admin_check():
    # Parol va ID to'g'riligini tekshirish uchun test yo'li
    return jsonify({
        "admin_id": ADMIN_ID,
        "status": "Authorized" if ADMIN_PASS == 'farrux_pass_2026' else "Unauthorized"
    })

@app.route("/user/<int:uid>")
def get_user(uid):
    conn = db()
    c = conn.cursor()
    c.execute("SELECT coins FROM users WHERE id=?", (uid,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO users(id,coins) VALUES(?,0)", (uid,))
        conn.commit()
        coins = 0
    else:
        coins = row[0]
    conn.close()
    return jsonify({"id": uid, "coins": coins})

@app.route("/click/<int:uid>")
def click(uid):
    conn = db()
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users(id,coins) VALUES(?,0)", (uid,))
    c.execute("UPDATE users SET coins = coins + 1 WHERE id=?", (uid,))
    conn.commit()
    c.execute("SELECT coins FROM users WHERE id=?", (uid,))
    coins = c.fetchone()[0]
    conn.close()
    return jsonify({"msg": "+1 coin", "coins": coins})

# ================= RUN ALL =================
if __name__ == "__main__":
    # Telegram botni alohida oqimda (thread) fonda ishga tushiramiz
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Flask API-ni asosiy oqimda ishga tushiramiz
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)