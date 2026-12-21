import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, Update
from telegram.ext import Application, CommandHandler, ContextTypes
from app.config import settings

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not settings.mini_app_url.startswith("https://"):
        await update.message.reply_text("Set MINI_APP_URL to your HTTPS Mini App URL before launch.")
        return
    keyboard = [[InlineKeyboardButton("Open Bulk Manager", web_app=WebAppInfo(url=settings.mini_app_url))]]
    await update.message.reply_text("Manage product records and order tracking:", reply_markup=InlineKeyboardMarkup(keyboard))

def main():
    if not settings.bot_token:
        raise RuntimeError("Set BOT_TOKEN in .env")
    app = Application.builder().token(settings.bot_token).build()
    app.add_handler(CommandHandler("start", start))
    asyncio.set_event_loop(asyncio.new_event_loop())
    app.run_polling()

if __name__ == "__main__":
    main()
