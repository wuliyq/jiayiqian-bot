# get_group_id.py

from telegram import Update
from telegram.ext import Application, MessageHandler, filters

BOT_TOKEN = "8306138987:AAFVo2YeKm9BJoQipa-SgLtrvLZyfOnXxZw"


async def print_chat_id(update: Update, context):
    """This will print the chat ID when you send any message in the group"""
    chat_id = update.effective_chat.id
    chat_name = update.effective_chat.title

    print(f"📍 Chat Name: {chat_name}")
    print(f"🆔 Chat ID: {chat_id}")
    print(f"Copy this number to config.py as ADMIN_GROUP_ID")

    await update.message.reply_text(f"This group's ID is: {chat_id}")


# Set up the bot
application = Application.builder().token(BOT_TOKEN).build()
application.add_handler(MessageHandler(filters.ALL, print_chat_id))

print("🤖 Bot is running! Send any message in your group to see the chat ID...")
application.run_polling()