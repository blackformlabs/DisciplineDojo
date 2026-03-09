import datetime
from telegram.ext import ContextTypes
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db
from utils import ui_templates

async def send_reminders_job(context: ContextTypes.DEFAULT_TYPE):
    """
    Runs every minute. Checks the database for any reminders that match
    the current time HH:MM, and sends them to the respective users.
    """
    now = datetime.datetime.now()
    current_time_str = now.strftime("%H:%M")
    
    due_reminders = db.get_due_reminders(current_time_str)
    
    for rem in due_reminders:
        reminder_id = rem['reminder_id']
        challenge_title = rem['title']
        telegram_id = rem['telegram_id']
        time_str = rem['time']
        
        msg = ui_templates.format_reminder_message(challenge_title, time_str)
        keyboard = ui_templates.get_reminder_keyboard(reminder_id)
        
        try:
            await context.bot.send_message(
                chat_id=telegram_id,
                text=msg,
                reply_markup=keyboard,
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"Failed to send reminder {reminder_id} to user {telegram_id}: {e}")

async def strict_mode_check_job(context: ContextTypes.DEFAULT_TYPE):
    """
    Runs daily or check every hour.
    Detects if past reminders were logged as "completed".
    If someone missed a reminder entirely, reset their streak.
    (This is a simplified demo logic block)
    """
    now = datetime.datetime.now()
    yesterday = now - datetime.timedelta(days=1)
    yesterday_str = yesterday.strftime("%Y-%m-%d")
    
    # We query for all users who had a challenge active yesterday
    # and if they do not have a log entry with status 'completed' on `yesterday_str`,
    # their streak gets zeroed out.
    
    with __import__("sqlite3").connect(db.DB_PATH) as conn:
        conn.row_factory = __import__("sqlite3").Row
        c = conn.cursor()
        
        c.execute('''
            SELECT c.id as challenge_id, u.telegram_id, u.streak
            FROM challenges c
            JOIN users u ON c.user_id = u.id
            WHERE c.created_at <= ?
        ''', (now.strftime("%Y-%m-%d %H:%M:%S"),))
        
        for row in c.fetchall():
            challenge_id = row['challenge_id']
            tg_id = row['telegram_id']
            current_streak = row['streak']
            
            # Check logs
            c.execute('''
                SELECT id FROM logs 
                WHERE challenge_id = ? AND date = ? AND status = 'completed'
            ''', (challenge_id, yesterday_str))
            
            if not c.fetchone() and current_streak > 0:
                print(f"User {tg_id} missed Challenge {challenge_id}. Resetting streak.")
                db.reset_streak(tg_id)
                
                try:
                    await context.bot.send_message(
                        chat_id=tg_id,
                        text="💀 You missed your discipline window yesterday. Your streak has been reset to 0."
                    )
                except:
                    pass
