# bot.py - Simple Test Version

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from config import BOT_TOKEN, ADMIN_GROUP_ID

print(f"🤖 Bot Token: {BOT_TOKEN[:10]}...")
print(f"👥 Admin Group ID: {ADMIN_GROUP_ID}")


# Simple command: /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responds when someone types /start"""
    await update.message.reply_text(
        "👋 Hello! I'm Jiayiqian!\n"
        "I'm now active in your admin group."
    )


# Simple command: /test_group
async def test_group(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a test message to the admin group"""
    try:
        await context.bot.send_message(
            chat_id=ADMIN_GROUP_ID,
            text="🧪 Test message from bot!\nIf you see this, the group connection works! ✅"
        )
        await update.message.reply_text("✅ Test message sent to admin group!")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


# Main function to run the bot
def main():
    """Start the bot"""
    print("🚀 Starting bot...")

    # Create the bot application
    application = Application.builder().token(BOT_TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("test_group", test_group))

    # Start the bot
    print("✅ Bot is running! Press Ctrl+C to stop.")
    application.run_polling()


if __name__ == '__main__':
    main()