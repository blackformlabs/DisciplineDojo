from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

# ─── Rank Emoji Map ────────────────────────────────────────────
RANK_EMOJIS = {
    "Beginner Sorcerer": "🌑",
    "Grade 4 Sorcerer": "🌘",
    "Grade 3 Sorcerer": "🌗",
    "Grade 2 Sorcerer": "🌖",
    "Grade 1 Sorcerer": "🌕",
    "Special Grade Sorcerer": "💎",
    "Domain Master": "👁‍🗨",
}

RANK_TITLES = {
    "Beginner Sorcerer": "Beginner Sorcerer",
    "Grade 4 Sorcerer": "Grade 4 Sorcerer",
    "Grade 3 Sorcerer": "Grade 3 Sorcerer",
    "Grade 2 Sorcerer": "Grade 2 Sorcerer",
    "Grade 1 Sorcerer": "Grade 1 Sorcerer",
    "Special Grade Sorcerer": "Special Grade",
    "Domain Master": "Domain Master",
}

# ─── Keyboards ──────────────────────────────────────────────────

# ─── Persistent Reply Keyboard (bottom of chat) ─────────────────

MENU_BTN_CREATE   = "⚡ Create Challenge"
MENU_BTN_CHALLENGES = "📋 My Challenges"
MENU_BTN_PROFILE  = "👤 Profile"
MENU_BTN_LEADERBOARD = "🏆 Leaderboard"
MENU_BTN_BATTLE   = "⚔️ Battle Arena"
MENU_BTN_HELP     = "❓ How It Works"

def get_main_menu_keyboard():
    keyboard = [
        [KeyboardButton(MENU_BTN_CREATE)],
        [KeyboardButton(MENU_BTN_CHALLENGES), KeyboardButton(MENU_BTN_PROFILE)],
        [KeyboardButton(MENU_BTN_LEADERBOARD), KeyboardButton(MENU_BTN_BATTLE)],
        [KeyboardButton(MENU_BTN_HELP)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, is_persistent=True)

def get_reminder_keyboard(reminder_id: int):
    keyboard = [
        [InlineKeyboardButton("✅ Done — I completed it", callback_data=f"task_done_{reminder_id}")],
        [
            InlineKeyboardButton("⏳ Remind in 10m", callback_data=f"task_delay_{reminder_id}"),
            InlineKeyboardButton("❌ Skip", callback_data=f"task_skip_{reminder_id}"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)

def get_cancel_keyboard():
    keyboard = [[InlineKeyboardButton("❌ Cancel", callback_data="btn_cancel")]]
    return InlineKeyboardMarkup(keyboard)

# ─── Message Formatters ─────────────────────────────────────────

def format_welcome_message(name: str) -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⛩  *DISCIPLINE DOJO*  ⛩\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"Welcome, *{name}*.\n"
        "\n"
        "This is your training ground.\n"
        "Build discipline through daily challenges.\n"
        "\n"
        "🎯  Complete tasks\n"
        "⭐  Earn credits\n"
        "⚡  Level up your rank\n"
        "⚔️  Battle your friends\n"
        "\n"
        "_Your journey to mastery begins now._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_profile_message(name: str, credits: int, level: str, streak: int, progress_bar: str, active_challenges: int) -> str:
    rank_emoji = RANK_EMOJIS.get(level, "🌑")
    streak_fire = "🔥" * min(streak, 7) if streak > 0 else "💤"
    
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤  *{name}'s Dojo Profile*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"{rank_emoji}  *Rank:*  {level}\n"
        f"⭐  *Credits:*  {credits}\n"
        f"🔥  *Streak:*  {streak} day{'s' if streak != 1 else ''}  {streak_fire}\n"
        f"📋  *Active Challenges:*  {active_challenges}\n"
        "\n"
        "┌─ Progress to Next Rank ─┐\n"
        f"│ {progress_bar} │\n"
        "└─────────────────────────┘\n"
        "\n"
        "_Keep training, sorcerer._"
    )

def format_leaderboard_message(top_users, bot) -> str:
    if not top_users:
        return (
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "🏆  *GLOBAL LEADERBOARD*\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "\n"
            "_No sorcerers ranked yet._\n"
            "_Be the first to claim the top spot!_"
        )

    medals = ["🥇", "🥈", "🥉"]
    lines = []
    for i, user in enumerate(top_users):
        medal = medals[i] if i < len(medals) else f"#{i+1}"
        creds = user['credits']
        tg_id = user['telegram_id']
        lines.append(f"  {medal}  `{tg_id}` — *{creds}* credits")
    
    board = "\n".join(lines)
    
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🏆  *GLOBAL LEADERBOARD*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"{board}\n"
        "\n"
        "_Complete tasks to climb the ranks!_"
    )

def format_reminder_message(challenge_title: str, time_str: str) -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🔔  *DISCIPLINE REMINDER*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"📝  *Challenge:*\n"
        f"     {challenge_title}\n"
        "\n"
        f"⏰  *Scheduled:*  {time_str}\n"
        "\n"
        "_Stay consistent. Stay powerful._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_task_completed_message(credits_gained: int, total_credits: int, streak: int, level: str, progress_bar: str) -> str:
    rank_emoji = RANK_EMOJIS.get(level, "🌑")
    streak_fire = "🔥" * min(streak, 7)
    
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "✅  *TASK COMPLETED*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"  ⭐  *+{credits_gained} Credits*   →   Total: *{total_credits}*\n"
        f"  🔥  Streak: *{streak}* day{'s' if streak != 1 else ''}  {streak_fire}\n"
        f"  {rank_emoji}  Rank: *{level}*\n"
        "\n"
        f"  {progress_bar}\n"
        "\n"
        "_Your discipline grows stronger._"
    )

def format_level_up_message(new_level: str) -> str:
    rank_emoji = RANK_EMOJIS.get(new_level, "⚡")
    
    return (
        "\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚡⚡⚡  *LEVEL UP*  ⚡⚡⚡\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "_Your discipline has evolved._\n"
        "\n"
        f"You are now a\n"
        f"{rank_emoji}  *{new_level}*\n"
        "\n"
        "_The power within you awakens._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_challenge_created_message(title: str, days: int, times: list) -> str:
    time_list = "  │  ".join(times)
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎯  *CHALLENGE CREATED*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"📝  *{title}*\n"
        "\n"
        f"📅  Duration: *{days}* day{'s' if days != 1 else ''}\n"
        f"⏰  Reminders: `{time_list}`\n"
        "\n"
        "_Your Dojo training begins now._\n"
        "_Stay disciplined, sorcerer._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_my_challenges_message(challenges) -> str:
    if not challenges:
        return (
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "📋  *MY CHALLENGES*\n"
            "━━━━━━━━━━━━━━━━━━━━━━\n"
            "\n"
            "_You have no active challenges._\n"
            "_Press ⚡ Create Challenge to begin!_"
        )

    lines = []
    for i, ch in enumerate(challenges, 1):
        started = ch['created_at'].split()[0] if ch['created_at'] else "—"
        lines.append(
            f"  *{i}.*  {ch['title']}\n"
            f"      📅 {ch['days']} days  •  Started: {started}"
        )
    challenge_list = "\n\n".join(lines)
    
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "📋  *MY CHALLENGES*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"{challenge_list}\n"
        "\n"
        "_Keep going. Consistency is power._"
    )

def format_battle_hosted_message(invite_link: str) -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚔️  *BATTLE HOSTED*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "Challenge a friend to a\n"
        "*7-day Discipline Duel*\n"
        "\n"
        "📜 *Rules:*\n"
        "  • Both players complete daily tasks\n"
        "  • First to miss a day *loses*\n"
        "  • Winner gets *+50 bonus credits* 🏆\n"
        "\n"
        "📎 *Share this link with your rival:*\n"
        f"`{invite_link}`\n"
        "\n"
        "_May the most disciplined prevail._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_battle_started_message() -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚔️  *BATTLE STARTED*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "Both warriors are now locked in.\n"
        "\n"
        "🗓  Duration: *7 days*\n"
        "⚠️  First to miss = *defeat*\n"
        "🏆  Winner gets *+50 credits*\n"
        "\n"
        "_The arena is set. Fight with discipline._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_battle_invite_message(battle_id: str) -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "⚔️  *BATTLE INVITATION*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        f"You've been challenged!\n"
        f"Battle ID: `{battle_id}`\n"
        "\n"
        "Press the button below to accept.\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def get_join_battle_keyboard(battle_id: str):
    keyboard = [[InlineKeyboardButton("⚔️ Accept Challenge", callback_data=f"btn_join_{battle_id}")]]
    return InlineKeyboardMarkup(keyboard)

def format_help_message() -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "❓  *HOW IT WORKS*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "*1.*  ⚡ Create a discipline challenge\n"
        "*2.*  ⏰ Set daily reminder times\n"
        "*3.*  ✅ Mark tasks complete when done\n"
        "*4.*  ⭐ Earn *+10 credits* per task\n"
        "*5.*  📈 Level up your sorcerer rank\n"
        "*6.*  ⚔️ Challenge friends to battles\n"
        "\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "🎖  *RANK SYSTEM*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "  🌑  Beginner Sorcerer   *(0)*\n"
        "  🌘  Grade 4 Sorcerer    *(20)*\n"
        "  🌗  Grade 3 Sorcerer    *(40)*\n"
        "  🌖  Grade 2 Sorcerer    *(80)*\n"
        "  🌕  Grade 1 Sorcerer    *(150)*\n"
        "  💎  Special Grade         *(300)*\n"
        "  👁  Domain Master        *(500)*\n"
        "\n"
        "_Rise through the ranks. Prove your power._"
    )

def format_streak_reset_message() -> str:
    return (
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "💀  *DISCIPLINE FAILED*\n"
        "━━━━━━━━━━━━━━━━━━━━━━\n"
        "\n"
        "You skipped your task.\n"
        "Your streak has been *reset to 0*.\n"
        "\n"
        "_A true sorcerer never gives up._\n"
        "_Start again tomorrow._\n"
        "━━━━━━━━━━━━━━━━━━━━━━"
    )

def format_delay_message() -> str:
    return (
        "⏳  *Reminder Delayed*\n"
        "\n"
        "I'll remind you again in *10 minutes*.\n"
        "_Don't forget, warrior._"
    )
