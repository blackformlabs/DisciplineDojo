from dataclasses import dataclass
from typing import Optional

@dataclass
class User:
    id: int
    telegram_id: int
    credits: int
    level: str
    streak: int
    
@dataclass
class Challenge:
    id: int
    user_id: int
    title: str
    days: int
    created_at: str
    
@dataclass
class Reminder:
    id: int
    challenge_id: int
    time: str

@dataclass
class Log:
    id: int
    challenge_id: int
    date: str
    status: str

@dataclass
class Battle:
    id: int
    player1_id: int
    player2_id: int
    start_date: str
    status: str
