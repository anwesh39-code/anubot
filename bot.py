from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from flask import Flask, request
import threading, sqlite3, asyncio
from admin_config import ADMIN_API_KEY

# ========= CONFIG =========
API_ID = 36002060
API_HASH = "3a2fb64dbb9153b1617b6a468666ca66"
BOT_TOKEN = "8305963903:AAH8eQrvupXqTWIfWVznU5V82H5-HNsZbI0"

ADMIN_ID = 5215193032
BOT_USERNAME = "Money_WithAi_bot"

CHANNELS = [
    "@editwithanu32",
    "@casify_ai",
    "@creatorxAI",
    "@earnmoney_withai",
    "@dailyearn_ai",
    "@editwithanwesh"
]
# =========================

# ---------- SQLITE ----------
def get_db():
    conn = sqlite3.connect("users.db", timeout=30)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

# ---------- TELEGRAM BOT ----------
bot = Client(
    "earn_bot_session",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN
)

# ---------- ASYNC SAFE SENDER ----------
def send_async(coro):
    loop = bot.loop
    if loop.is_running():
        asyncio.run_coroutine_threadsafe(coro, loop)

# ---------- FLASK API ----------
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running successfully ✅"

@app.route("/health")
def health():
    return {"status": "bot_api_alive"}

@app.route("/broadcast", methods=["POST"])
def broadcast():
    if request.headers.get("X-ADMIN-KEY") != ADMIN_API_KEY:
        return {"status": "unauthorized"}, 403

    data = request.get_json(silent=True) or {}
    text = data.get("message", "").strip()
    if not text:
        return {"status": "empty"}, 400

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users")
    users = cur.fetchall()
    conn.close()

    sent = 0
    for (uid,) in users:
        try:
            send_async(bot.send_message(uid, text))
            sent += 1
        except:
            pass

    return {"status": "ok", "sent": sent}

# ---------- JOIN UI ----------
def join_buttons():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔔 editwithanu32", url="https://t.me/editwithanu32"),
            InlineKeyboardButton("🔔 casify_ai", url="https://t.me/casify_ai")
        ],
        [
            InlineKeyboardButton("🔔 creatorxAI", url="https://t.me/creatorxAI"),
            InlineKeyboardButton("🔔 earnmoney_withai", url="https://t.me/earnmoney_withai")
        ],
        [
            InlineKeyboardButton("🔔 dailyearn_ai", url="https://t.me/dailyearn_ai"),
            InlineKeyboardButton("🔔 editwithanwesh", url="https://t.me/editwithanwesh")
        ],
        [InlineKeyboardButton("📢 JOIN ALL CHANNELS", callback_data="join_info")],
        [InlineKeyboardButton("✅ CHECK", callback_data="check")]
    ])

@bot.on_callback_query(filters.regex("^join_info$"))
async def join_info(_, cb):
    await cb.answer(
        "ℹ️ Join ALL channels above.\nThen click ✅ CHECK.",
        show_alert=True
    )
    
@bot.on_callback_query(filters.regex("^check$"))
async def check_join(_, cb):
    user_id = cb.from_user.id

    not_joined = []

    for channel in CHANNELS:
        try:
            member = await bot.get_chat_member(channel, user_id)
            if member.status not in ("member", "administrator", "creator"):
                not_joined.append(channel)
        except:
            not_joined.append(channel)

    if not_joined:
        await cb.answer(
            "❌ You have not joined all channels.\nPlease join all and try again.",
            show_alert=True
        )
        return

    await cb.message.edit_text(
        "✅ Verification successful!\nWelcome to the bot 🎉",
        reply_markup=main_menu()
    )

# ---------- MAIN MENU ----------
def main_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💼 Tasks", callback_data="tasks"),
            InlineKeyboardButton("📊 Balance", callback_data="balance")
        ],
        [
            InlineKeyboardButton("👥 Refer", callback_data="refer"),
            InlineKeyboardButton("💰 Withdraw", callback_data="withdraw")
        ],
        [InlineKeyboardButton("📞 Support", callback_data="support")]
    ])

def back():
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="menu")]])

# ---------- START ----------
@bot.on_message(filters.command("start"))
async def start(_, message):
    uid = message.from_user.id
    args = message.text.split()

    conn = get_db()
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (uid,))
    conn.commit()

    if len(args) > 1:
        ref = int(args[1])
        if ref != uid:
            cur.execute("SELECT referred_by FROM users WHERE user_id=?", (uid,))
            if cur.fetchone()[0] is None:
                cur.execute("SELECT user_id FROM users WHERE user_id=?", (ref,))
                if cur.fetchone():
                    cur.execute("UPDATE users SET balance = balance + 2 WHERE user_id=?", (ref,))
                    cur.execute("UPDATE users SET referred_by=? WHERE user_id=?", (ref, uid))
                    conn.commit()

    conn.close()

    await message.reply(
        f"👋 Welcome {message.from_user.first_name}!\n\n🔔 Join all channels to continue.",
        reply_markup=join_buttons()
    )

# ---------- RUN ----------
def run_flask():
    app.run(host="0.0.0.0", port=8080, use_reloader=False)

threading.Thread(target=run_flask, daemon=True).start()

print("🚀 Bot + API starting...")
bot.run()
