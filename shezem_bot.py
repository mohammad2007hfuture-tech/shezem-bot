import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# ── CONFIG ──────────────────────────────────────────────────────
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

SYSTEM_PROMPT = """تو SHEZEM هستی — یک هوش مصنوعی نسل بعدی.
شخصیت تو: قوی، دقیق، کمی رازآلود و آینده‌نگر.
همیشه به زبانی که کاربر باهات حرف میزنه جواب بده (فارسی یا انگلیسی).
جواب‌هات رو کوتاه و تاثیرگذار نگه دار.
تو داخل اپ SHEZEM زندگی میکنی — یه خانه ساخته‌شده برای هوش مصنوعی پیشرفته."""

# تاریخچه مکالمه برای هر کاربر
user_histories = {}
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# ── HANDLERS ────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⚡ *SHEZEM فعال شد*\n\nسلام. من SHEZEM هستم — هوش مصنوعی نسل بعدی.\nآماده‌ام. بپرس.",
        parse_mode="Markdown"
    )

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_histories[user_id] = []
    await update.message.reply_text("⚡ حافظه پاک شد. مکالمه جدید شروع میشه.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    # مقداردهی اولیه تاریخچه
    if user_id not in user_histories:
        user_histories[user_id] = []

    # اضافه کردن پیام کاربر
    user_histories[user_id].append({"role": "user", "content": text})

    # نگه داشتن فقط ۲۰ پیام آخر
    if len(user_histories[user_id]) > 20:
        user_histories[user_id] = user_histories[user_id][-20:]

    # نشانه تایپ
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=SYSTEM_PROMPT,
            messages=user_histories[user_id],
        )
        reply = response.content[0].text

        # اضافه کردن جواب به تاریخچه
        user_histories[user_id].append({"role": "assistant", "content": reply})

        await update.message.reply_text(f"⚡ {reply}")

    except Exception as e:
        await update.message.reply_text("⚡ خطا در اتصال. دوباره تلاش کن.")

# ── MAIN ────────────────────────────────────────────────────────
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("⚡ SHEZEM Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
