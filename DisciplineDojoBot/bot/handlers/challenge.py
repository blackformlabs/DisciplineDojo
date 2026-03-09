from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
import sqlite3
import datetime
from database import db
from utils import time_parser, levels, ui_templates

TITLE, DAYS, TIMES = range(3)

# ─── Challenge Creation Conversation ────────────────────────────

async def create_challenge_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    msg = (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚡  *NEW CHALLENGE*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "What discipline challenge do you\n"
        "want to commit to?\n"
        "\n"
        "_Example:_\n"
        "_\"Cook at home and clean utensils\"_\n"
        "_\"Read 20 pages of a book\"_\n"
        "_\"Meditate for 10 minutes\"_"
    )

    await update.message.reply_text(msg, parse_mode="Markdown")
    return TITLE

async def title_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data['challenge_title'] = update.message.text

    reply_keyboard = [["1 day", "3 days"], ["7 days", "30 days"], ["Custom"]]

    msg = (
        "📅  *For how many days?*\n"
        "\n"
        "_Choose a duration below:_"
    )

    await update.message.reply_text(
        msg,
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, resize_keyboard=True
        ),
    )
    return DAYS

async def days_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text.lower()
    days = 7
    if "day" in text:
        try:
            days = int(text.split(" ")[0])
        except ValueError:
            pass
    elif text.isdigit():
        days = int(text)

    context.user_data['challenge_days'] = days

    msg = (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⏰  *SET REMINDER TIMES*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "When should I remind you?\n"
        "\n"
        "Format: `hh:mm am/pm`\n"
        "Multiple: separate with `;`\n"
        "\n"
        "_Examples:_\n"
        "`09:00 am`\n"
        "`07:00 am ; 01:00 pm ; 09:00 pm`"
    )

    await update.message.reply_text(
        msg,
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return TIMES

async def times_received(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    time_str = update.message.text
    success, parsed_times, error_msg = time_parser.parse_time_string(time_str)

    if not success:
        await update.message.reply_text(
            f"❌  {error_msg}\n\n_Please try again using the format above._",
            parse_mode="Markdown"
        )
        return TIMES

    user_id = update.effective_user.id
    title = context.user_data['challenge_title']
    days = context.user_data['challenge_days']

    challenge_id = db.create_challenge(user_id, title, days)
    db.add_reminders(challenge_id, parsed_times)

    msg = ui_templates.format_challenge_created_message(title, days, parsed_times)

    await update.message.reply_text(msg, parse_mode="Markdown")
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "❌  Challenge creation cancelled.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

# ─── Delayed Reminder Job ───────────────────────────────────────

async def send_delayed_reminder(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    chat_id, msg, keyboard = job.data
    await context.bot.send_message(
        chat_id=chat_id,
        text=msg,
        reply_markup=keyboard,
        parse_mode="Markdown"
    )

# ─── Task Completion Callbacks ──────────────────────────────────

async def handle_task_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    parts = data.split("_")
    action = parts[1]
    reminder_id = int(parts[2])

    if action == "done":
        user_id = update.effective_user.id
        user_data = db.get_user(user_id)

        old_credits = user_data['credits']
        old_level = user_data['level']
        streak = user_data['streak'] + 1
        new_credits = old_credits + 10

        new_level, progress_bar = levels.calculate_level_and_progress(new_credits)
        db.update_user_stats(user_id, new_credits, new_level, streak)

        # Log completion
        with sqlite3.connect(db.DB_PATH) as conn:
            c = conn.cursor()
            c.execute("SELECT challenge_id FROM reminders WHERE id = ?", (reminder_id,))
            row = c.fetchone()
            if row:
                db.log_completion(row[0], datetime.datetime.now().strftime("%Y-%m-%d"), "completed")

        msg = ui_templates.format_task_completed_message(
            credits_gained=10,
            total_credits=new_credits,
            streak=streak,
            level=new_level,
            progress_bar=progress_bar
        )

        if new_level != old_level:
            msg += "\n" + ui_templates.format_level_up_message(new_level)

        await query.edit_message_text(msg, parse_mode="Markdown")

    elif action == "delay":
        original_msg = query.message.text
        keyboard = query.message.reply_markup

        context.job_queue.run_once(
            send_delayed_reminder,
            600,
            data=(update.effective_chat.id, original_msg, keyboard)
        )
        await query.edit_message_text(ui_templates.format_delay_message(), parse_mode="Markdown")

    elif action == "skip":
        user_id = update.effective_user.id
        db.reset_streak(user_id)
        await query.edit_message_text(ui_templates.format_streak_reset_message(), parse_mode="Markdown")
