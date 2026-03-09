import os
import sqlite3
from typing import List, Optional

DB_PATH = os.path.join(os.path.dirname(__file__), "dojo.db")

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER UNIQUE NOT NULL,
                credits INTEGER DEFAULT 0,
                level TEXT DEFAULT 'Beginner Sorcerer',
                streak INTEGER DEFAULT 0
            )
        ''')

        # Create challenges table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS challenges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                days INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')

        # Create reminders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                challenge_id INTEGER NOT NULL,
                time TEXT NOT NULL,
                FOREIGN KEY(challenge_id) REFERENCES challenges(id)
            )
        ''')

        # Create logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                challenge_id INTEGER NOT NULL,
                date DATE NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY(challenge_id) REFERENCES challenges(id)
            )
        ''')

        # Create battles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS battles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player1_id INTEGER NOT NULL,
                player2_id INTEGER,
                start_date TIMESTAMP,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY(player1_id) REFERENCES users(id),
                FOREIGN KEY(player2_id) REFERENCES users(id)
            )
        ''')
        
        conn.commit()

def add_user(telegram_id: int):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO users (telegram_id) VALUES (?)", (telegram_id,))
        conn.commit()

def get_user(telegram_id: int):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
        return cursor.fetchone()

def update_user_stats(telegram_id: int, credits: int, new_level: str, streak: int):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users 
            SET credits = ?, level = ?, streak = ?
            WHERE telegram_id = ?
        ''', (credits, new_level, streak, telegram_id))
        conn.commit()

def reset_streak(telegram_id: int):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET streak = 0 WHERE telegram_id = ?", (telegram_id,))
        conn.commit()

def get_top_users(limit: int = 10):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT telegram_id, credits FROM users ORDER BY credits DESC LIMIT ?", (limit,))
        return cursor.fetchall()
        
def create_challenge(telegram_id: int, title: str, days: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (telegram_id,))
        user_id = cursor.fetchone()[0]
        
        cursor.execute('''
            INSERT INTO challenges (user_id, title, days) 
            VALUES (?, ?, ?)
        ''', (user_id, title, days))
        conn.commit()
        return cursor.lastrowid

def add_reminders(challenge_id: int, times: List[str]):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        for time in times:
            cursor.execute('''
                INSERT INTO reminders (challenge_id, time) 
                VALUES (?, ?)
            ''', (challenge_id, time))
        conn.commit()

def get_due_reminders(current_time: str):
    """Get reminders due exactly at the current_time (e.g. '14:30')"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT r.id as reminder_id, r.time, c.id as challenge_id, c.title, u.telegram_id
            FROM reminders r
            JOIN challenges c ON r.challenge_id = c.id
            JOIN users u ON c.user_id = u.id
            WHERE r.time = ?
        ''', (current_time,))
        return cursor.fetchall()

def log_completion(challenge_id: int, date: str, status: str):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO logs (challenge_id, date, status) 
            VALUES (?, ?, ?)
        ''', (challenge_id, date, status))
        conn.commit()

def create_battle(player1_telegram_id: int) -> int:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (player1_telegram_id,))
        player1_id = cursor.fetchone()[0]
        
        cursor.execute("INSERT INTO battles (player1_id) VALUES (?)", (player1_id,))
        conn.commit()
        return cursor.lastrowid

def join_battle(battle_id: int, player2_telegram_id: int, start_date: str) -> bool:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT status FROM battles WHERE id = ?", (battle_id,))
        row = cursor.fetchone()
        if not row or row[0] != 'pending':
            return False
            
        cursor.execute("SELECT id FROM users WHERE telegram_id = ?", (player2_telegram_id,))
        p_row = cursor.fetchone()
        if not p_row:
             return False
        player2_id = p_row[0]
        
        cursor.execute('''
            UPDATE battles 
            SET player2_id = ?, start_date = ?, status = 'active'
            WHERE id = ?
        ''', (player2_id, start_date, battle_id))
        conn.commit()
        return True

def get_active_battles():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM battles WHERE status = 'active'")
        return cursor.fetchall()

def complete_battle(battle_id: int, winner_telegram_id: int):
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE battles SET status = 'completed' WHERE id = ?", (battle_id,))
        # Give bonus
        cursor.execute("UPDATE users SET credits = credits + 50 WHERE telegram_id = ?", (winner_telegram_id,))
        conn.commit()
