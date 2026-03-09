from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db
from utils import ui_templates

async def start_battle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    bot_username = context.bot.username

    battle_id = db.create_battle(user_id)
    invite_link = f"https://t.me/{bot_username}?start=battle_{battle_id}"

    msg = ui_templates.format_battle_hosted_message(invite_link)
    await update.message.reply_text(msg, parse_mode="Markdown")

async def join_battle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Check if coming from callback (inline button)
    battle_id = None
    if update.callback_query:
        data = update.callback_query.data
        if data.startswith("btn_join_"):
            battle_id = data.replace("btn_join_", "")
    elif 'joining_battle' in context.user_data:
        battle_id = context.user_data['joining_battle']

    if not battle_id:
        msg = "⚔️  You don't have a pending battle invitation.\nAsk a friend to send you a battle link!"
        if update.callback_query:
            await update.callback_query.message.reply_text(msg)
            await update.callback_query.answer()
        else:
            await update.message.reply_text(msg)
        return

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    success = db.join_battle(battle_id, user_id, now)

    if 'joining_battle' in context.user_data:
        del context.user_data['joining_battle']

    if success:
        msg = ui_templates.format_battle_started_message()
        if update.callback_query:
            await update.callback_query.message.reply_text(msg, parse_mode="Markdown")
            await update.callback_query.answer()
        else:
            await update.message.reply_text(msg, parse_mode="Markdown")
    else:
        err = "❌  Could not join battle. It may already be active or invalid."
        if update.callback_query:
            await update.callback_query.message.reply_text(err)
            await update.callback_query.answer()
        else:
            await update.message.reply_text(err)

async def battle_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    battles = db.get_active_battles()

    if not battles:
        msg = (
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚔️  *BATTLE STATUS*\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "\n"
            "_No active battles right now._\n"
            "_Start one with_ ⚔️ *Battle Arena*"
        )
    else:
        lines = []
        for b in battles:
            started = b['start_date'].split()[0] if b['start_date'] else "—"
            lines.append(f"  ⚔️  Battle #{b['id']}  •  Started: {started}")
        battle_list = "\n".join(lines)
        msg = (
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚔️  *ACTIVE BATTLES*\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "\n"
            f"{battle_list}\n"
            "\n"
            "_Stay disciplined. Don't let your rival win._"
        )

    await update.message.reply_text(msg, parse_mode="Markdown")
