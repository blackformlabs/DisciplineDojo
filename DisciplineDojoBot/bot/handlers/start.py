from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db
from utils import ui_templates

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles the /start command — sends welcome + shows persistent keyboard"""
    user_id = update.effective_user.id
    name = update.effective_user.first_name

    # Check if this is a deep link for a battle
    if context.args and context.args[0].startswith("battle_"):
        battle_id = context.args[0].split("_")[1]
        context.user_data['joining_battle'] = battle_id
        db.add_user(user_id)

        msg = ui_templates.format_battle_invite_message(battle_id)
        keyboard = ui_templates.get_join_battle_keyboard(battle_id)
        await update.message.reply_text(msg, reply_markup=keyboard, parse_mode="Markdown")
        return

    db.add_user(user_id)

    await update.message.reply_text(
        text=ui_templates.format_welcome_message(name),
        reply_markup=ui_templates.get_main_menu_keyboard(),
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handles /help command or the ❓ How It Works button"""
    msg = ui_templates.format_help_message()

    if update.callback_query:
        await update.callback_query.message.reply_text(msg, parse_mode="Markdown")
        await update.callback_query.answer()
    else:
        await update.message.reply_text(msg, parse_mode="Markdown")
