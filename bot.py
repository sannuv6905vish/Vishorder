
import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, Update
from telegram.ext import Application, CommandHandler, ContextTypes
from app.config import settings


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not settings.mini_app_url.startswith("https://"):
        await update.message.reply_text(
            "Set MINI_APP_URL to your HTTPS Mini App URL."
        )
        return

    keyboard = [[
        InlineKeyboardButton(
            "Open Bulk Manager",
            web_app=WebAppInfo(url=settings.mini_app_url)
        )
    ]]

    await update.message.reply_text(
        "Manage product records and order tracking:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def run_bot():
    if not settings.bot_token:
        raise RuntimeError("Set BOT_TOKEN in environment variables.")

    app = Application.builder().token(settings.bot_token).build()

    app.add_handler(CommandHandler("start", start))

    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    print("Telegram bot started successfully!")

    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


def main():
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
