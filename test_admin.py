# test_admin.py - Simulate booking requests

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from config import BOT_TOKEN, ADMIN_GROUP_ID
import random

# Fake booking data for testing
FAKE_BOOKINGS = [
    {
        "id": "BK001",
        "name": "Alice Tan",
        "email": "alice@u.nus.edu",
        "room": "A-05-12",
        "telegram": "@alice_tan",
        "location": "Study Room 1",
        "date": "2025-10-20",
        "time": ["14:00-15:00", "15:00-16:00"],
        "purpose": "Group project discussion"
    },
    {
        "id": "BK002",
        "name": "Bob Lee",
        "email": "bob@u.nus.edu",
        "room": "B-03-08",
        "telegram": "@boblee",
        "location": "Music Room",
        "date": "2025-10-21",
        "time": ["10:00-11:00"],
        "purpose": "Piano practice"
    },
    {
        "id": "BK003",
        "name": "Charlie Wong",
        "email": "charlie@u.nus.edu",
        "room": "C-07-15",
        "telegram": "@cwong",
        "location": "Study Room 2",
        "date": "2025-10-22",
        "time": ["19:00-20:00", "20:00-21:00", "21:00-22:00"],
        "purpose": "CCA meeting preparation"
    }
]

# Store which booking is being processed
pending_rejections = {}


# Command: Simulate a new booking
async def simulate_booking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Simulate a user making a booking"""

    # Pick a random fake booking
    booking = random.choice(FAKE_BOOKINGS)

    # Format the message
    message = f"""
🔔 **NEW BOOKING REQUEST**

📋 Booking ID: `{booking['id']}`
👤 Name: {booking['name']}
📧 Email: {booking['email']}
🏠 Room: {booking['room']}
📱 Telegram: {booking['telegram']}

📍 Location: **{booking['location']}**
📅 Date: {booking['date']}
⏰ Time Slots: {', '.join(booking['time'])}
📝 Purpose: {booking['purpose']}

─────────────────────
Please review and approve/reject this booking.
    """

    # Create buttons
    keyboard = [
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"approve_{booking['id']}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"reject_{booking['id']}")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Send to admin group
    await context.bot.send_message(
        chat_id=ADMIN_GROUP_ID,
        text=message,
        reply_markup=reply_markup,
        parse_mode='Markdown'
    )

    # Confirm to the person who ran the command
    await update.message.reply_text(
        f"✅ Simulated booking request sent to admin group!\n"
        f"Booking ID: {booking['id']}"
    )


# Handle Approve button
async def handle_approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Get booking ID from button
    booking_id = query.data.replace("approve_", "")

    # Get admin info
    admin = query.from_user
    admin_name = admin.first_name
    admin_username = admin.username or "unknown"

    # Update the message
    updated_message = f"{query.message.text}\n\n✅ **APPROVED** by @{admin_username} ({admin_name})"

    await query.edit_message_text(
        text=updated_message,
        parse_mode='Markdown'
    )

    # Send confirmation
    await context.bot.send_message(
        chat_id=ADMIN_GROUP_ID,
        text=f"✅ Booking `{booking_id}` approved by @{admin_username}",
        parse_mode='Markdown'
    )

    print(f"[LOG] Booking {booking_id} approved by {admin_name}")


# Handle Reject button
async def handle_reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Get booking ID from button
    booking_id = query.data.replace("reject_", "")
    admin_id = query.from_user.id

    # Store pending rejection
    pending_rejections[admin_id] = {
        "booking_id": booking_id,
        "message_id": query.message.message_id
    }

    # Update message to ask for reason
    await query.edit_message_text(
        text=f"{query.message.text}\n\n⚠️ **REJECTING...**\n"
             f"Please reply to this message with the reason for rejection.",
        parse_mode='Markdown'
    )

    print(f"[LOG] Admin {query.from_user.first_name} is rejecting booking {booking_id}")


# Handle rejection reason (when admin types a message)
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Capture rejection reasons"""

    # Only in admin group
    if update.message.chat.id != ADMIN_GROUP_ID:
        return

    admin_id = update.message.from_user.id

    # Check if this admin has a pending rejection
    if admin_id not in pending_rejections:
        return  # Not a rejection reason, ignore

    # Get rejection info
    rejection_info = pending_rejections[admin_id]
    booking_id = rejection_info['booking_id']
    reason = update.message.text

    admin = update.message.from_user
    admin_name = admin.first_name
    admin_username = admin.username or "unknown"

    # Send confirmation
    await update.message.reply_text(
        f"❌ Booking `{booking_id}` **REJECTED** by @{admin_username}\n"
        f"📝 Reason: {reason}\n\n"
        f"User has been notified.",
        parse_mode='Markdown'
    )

    # Clean up
    del pending_rejections[admin_id]

    print(f"[LOG] Booking {booking_id} rejected by {admin_name}. Reason: {reason}")


# Command: Show help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
🤖 **RC4 Booking Bot - Admin Test Commands**

📝 **Available Commands:**

`/simulate` - Generate a fake booking request
`/buttons` - Test button functionality
`/help` - Show this help message

🎯 **How to Test:**
1. Type `/simulate` to create a fake booking
2. Click Approve or Reject buttons
3. If rejecting, type your reason as a reply

👥 **Group Features:**
- Any admin can approve/reject
- Bot tracks who made the decision
- Rejection reasons are captured automatically
    """

    await update.message.reply_text(help_text, parse_mode='Markdown')


def main():
    print("🤖 Starting RC4 Booking Bot Test...")
    print(f"📱 Bot Token: {BOT_TOKEN[:10]}...")
    print(f"👥 Admin Group: {ADMIN_GROUP_ID}")

    application = Application.builder().token(BOT_TOKEN).build()

    # Add command handlers
    application.add_handler(CommandHandler("simulate", simulate_booking))
    application.add_handler(CommandHandler("help", help_command))

    # Add button handlers
    application.add_handler(CallbackQueryHandler(handle_approve, pattern='^approve_'))
    application.add_handler(CallbackQueryHandler(handle_reject, pattern='^reject_'))

    # Add message handler for rejection reasons
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Bot is running! Try these commands in your group:")
    print("   /simulate - Generate a fake booking")
    print("   /help - Show help message")
    print("\nPress Ctrl+C to stop.\n")

    application.run_polling()


if __name__ == '__main__':
    main()