from telegram import Update
from telegram.ext import ContextTypes
import sqlite3
from database import db
from utils import ui_templates, levels

async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles /profile command or 👤 Profile button"""
    user_id = update.effective_user.id
    name = update.effective_user.first_name

    user_data = db.get_user(user_id)
    if not user_data:
        db.add_user(user_id)
        user_data = db.get_user(user_id)

    credits = user_data['credits']
    streak = user_data['streak']

    with sqlite3.connect(db.DB_PATH) as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM challenges c JOIN users u ON c.user_id = u.id WHERE u.telegram_id = ?", (user_id,))
        active_challenges = c.fetchone()[0]

    current_level, progress_bar = levels.calculate_level_and_progress(credits)

    msg_text = ui_templates.format_profile_message(
        name=name,
        credits=credits,
        level=current_level,
        streak=streak,
        progress_bar=progress_bar,
        active_challenges=active_challenges
    )

    await update.message.reply_text(msg_text, parse_mode="Markdown")

async def leaderboard_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    top_users = db.get_top_users(10)
    msg = ui_templates.format_leaderboard_message(top_users, context.bot)
    await update.message.reply_text(msg, parse_mode="Markdown")

async def my_challenges_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    with sqlite3.connect(db.DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("""
            SELECT c.title, c.days, c.created_at
            FROM challenges c
            JOIN users u ON c.user_id = u.id
            WHERE u.telegram_id = ?
        """, (user_id,))
        challenges = c.fetchall()

    msg = ui_templates.format_my_challenges_message(challenges)
    await update.message.reply_text(msg, parse_mode="Markdown")
