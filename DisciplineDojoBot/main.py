import os
import sys

# Ensure imports work from app root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ConversationHandler, MessageHandler, filters
from bot.config import BOT_TOKEN
from bot.database import db
from bot.handlers import start, profile, battle, challenge
from bot.scheduler import reminders
from bot.utils.ui_templates import (
    MENU_BTN_CREATE, MENU_BTN_CHALLENGES, MENU_BTN_PROFILE,
    MENU_BTN_LEADERBOARD, MENU_BTN_BATTLE, MENU_BTN_HELP,
)

def main():
    # Initialize DB
    print("Initializing Database...")
    db.init_db()

    # Create Bot Application
    print("Starting Telegram Bot Application...")
    app = Application.builder().token(BOT_TOKEN).build()

    # Handlers Registration
    print("Registering Handlers...")

    # ── Commands ──────────────────────────────────────────────
    app.add_handler(CommandHandler("start", start.start_command))
    app.add_handler(CommandHandler("help", start.help_command))
    app.add_handler(CommandHandler("profile", profile.profile_command))
    app.add_handler(CommandHandler("leaderboard", profile.leaderboard_command))
    app.add_handler(CommandHandler("battle", battle.start_battle))
    app.add_handler(CommandHandler("joinbattle", battle.join_battle))
    app.add_handler(CommandHandler("battle_status", battle.battle_status))

    # ── Persistent Keyboard Button Presses (text-based) ──────
    app.add_handler(MessageHandler(filters.Regex(f"^{MENU_BTN_PROFILE}$"), profile.profile_command))
    app.add_handler(MessageHandler(filters.Regex(f"^{MENU_BTN_CHALLENGES}$"), profile.my_challenges_command))
    app.add_handler(MessageHandler(filters.Regex(f"^{MENU_BTN_LEADERBOARD}$"), profile.leaderboard_command))
    app.add_handler(MessageHandler(filters.Regex(f"^{MENU_BTN_BATTLE}$"), battle.start_battle))
    app.add_handler(MessageHandler(filters.Regex(f"^{MENU_BTN_HELP}$"), start.help_command))

    # ── Inline Callback Buttons (battle join, task actions) ───
    app.add_handler(CallbackQueryHandler(battle.join_battle, pattern="^btn_join_"))
    app.add_handler(CallbackQueryHandler(challenge.handle_task_callback, pattern="^task_"))

    # ── Challenge Creation Conversation ───────────────────────
    conv_handler = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex(f"^{MENU_BTN_CREATE}$"), challenge.create_challenge_start),
        ],
        states={
            challenge.TITLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, challenge.title_received)],
            challenge.DAYS: [MessageHandler(filters.TEXT & ~filters.COMMAND, challenge.days_received)],
            challenge.TIMES: [MessageHandler(filters.TEXT & ~filters.COMMAND, challenge.times_received)],
        },
        fallbacks=[CommandHandler("cancel", challenge.cancel)],
    )
    app.add_handler(conv_handler)

    # ── Scheduler ─────────────────────────────────────────────
    print("Setting up background scheduler...")
    job_queue = app.job_queue
    job_queue.run_repeating(reminders.send_reminders_job, interval=60, first=10)
    job_queue.run_repeating(reminders.strict_mode_check_job, interval=3600, first=60)

    # Start polling
    print(f"DisciplineDojo Bot is now running and polling for updates...")
    app.run_polling()

if __name__ == "__main__":
    main()
