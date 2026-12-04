import os
import uuid
import threading
import yt_dlp
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes
)

TOKEN = os.environ.get("9240799319:AAEQX--X_HssiAzbTqu4y7fg3nGh32OxGsI")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📖 درباره بات", callback_data="about")],
        [InlineKeyboardButton("🕐 ساعت چنده؟", callback_data="time")],
        [InlineKeyboardButton("🎲 یه عدد شانسی", callback_data="dice")],
        [InlineKeyboardButton("📥 دانلود از اینستا", callback_data="insta_dl")],
    ]
    await update.message.reply_text(
        "سلام! یکی از گزینه‌ها رو انتخاب کن 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "about":
        await query.edit_message_text("من یه ربات ساده ام که توسط Goji ساخته شدم")
    elif query.data == "time":
        import datetime
        now = datetime.datetime.now().strftime("%H:%M")
        await query.edit_message_text(f"الان ساعت {now} هست 🕐")
    elif query.data == "dice":
        import random
        await query.edit_message_text(f"عددت: {random.randint(1, 100)} 🎲")
    elif query.data == "insta_dl":
        context.user_data["waiting_link"] = True
        await query.edit_message_text("🔗 لینک کلیپ اینستا رو بفرست:")

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_link"):
        context.user_data["waiting_link"] = False
        await download_insta(update, context)
        return
    await update.message.reply_text(f"گفتی: {update.message.text}")

async def download_insta(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    msg = await update.message.reply_text("⏳ دارم دانلود می‌کنم...")
    filename = os.path.join(os.getcwd(), f"insta_{uuid.uuid4().hex}.mp4")
    try:
        ydl_opts = {"outtmpl": filename, "quiet": True, "format": "mp4/best"}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        with open(filename, "rb") as f:
            await update.message.reply_video(video=f)
        os.remove(filename)
        await msg.delete()
    except Exception as e:
        await msg.edit_text(f"❌ نشد دانلود کنم.\nعلت: {e}")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

flask_app = Flask(__name__)

@flask_app.route("/")
def home():
    return "bot is alive"

def run_flask():
    flask_app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    print("بات روشن شد...")
    app.run_polling()
      
