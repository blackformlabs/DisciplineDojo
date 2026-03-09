# DisciplineDojo Bot
A high-quality, gamified Telegram bot designed to help users build discipline through daily challenges.
Inspired by Jujutsu Kaisen's power system and features a social "Discipline Battle System".

## 🚀 Features
- **Create Challenges:** Users set custom goals ("Cook at home") and define daily reminder times (e.g. `09:00 pm`).
- **Reminders & Scheduler:** Built with APScheduler to push Telegram reminders dynamically exactly at specified times.
- **Anime Rank System:** Users gain `Credits` per task completed and rise through the ranks (Beginner Sorcerer -> Domain Master).
- **Strict Mode:** If a reminder expires without completion, the bot zeros out your streak.
- **Discipline Battles (Viral Feature):** Challenge friends to a 7-day duel using a Telegram Deep Link. First one to miss a daily challenge loses.
- **Premium UI:** Uses rich Markdown formatting, emojis, and Inline Keyboards.

---

## 🏗️ System Architecture & Folder Structure

```
DisciplineDojoBot/
├── README.md               # You are here
├── requirements.txt        # Python Dependencies
├── main.py                 # Application Entry Point & Job Queue init
└── bot/
    ├── config.py           # Tokens and Game Constants
    ├── database/           
    │   ├── db.py           # SQLite connection and query helpers
    │   └── models.py       # Dataclass maps to database tables
    ├── handlers/
    │   ├── start.py        # /start and Menus
    │   ├── challenge.py    # Conversation logic (Title->Days->Times) + Task Cbks
    │   ├── profile.py      # /profile UI and logic
    │   └── battle.py       # Creating and joining battle deep-links
    ├── scheduler/
    │   └── reminders.py    # APScheduler recurring jobs for sending pings
    └── utils/
        ├── levels.py       # XP logic and ASCII progress bar generator
        ├── time_parser.py  # Regex parsing of messy time strings
        └── ui_templates.py # Standardized markdown payloads and keyboards
```

---

## 🛠️ How to Run Locally

### 1. Prerequisites
- Python 3.9+
- A Telegram Bot Token from [@BotFather](https://t.me/BotFather)

### 2. Setup

Clone or enter the directory, then create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Provide Bot Token
Edit `bot/config.py` and replace the `BOT_TOKEN` string with your token, or export it to your environment:
```bash
export BOT_TOKEN="your_botfather_token_here"
```

### 4. Run the Bot
```bash
python main.py
```
*The database file `dojo.db` will be automatically generated inside `bot/database/` on first startup.*

### 5. Start Testing in Telegram
Open your bot in Telegram and send `/start`.

---

## 📦 Deployment Instructions (Production VPS/SaaS)

If you wish to deploy this as a 24/7 service (SaaS), it is recommended to run the bot as a background systemd service on an Ubuntu VPS, or via Docker.

### Systemd Setup (Ubuntu/Debian)

1. Create a service file: `sudo nano /etc/systemd/system/dojobot.service`
2. Add the following config (Update paths as needed):
```ini
[Unit]
Description=DisciplineDojo Telegram Bot
After=network.target

[Service]
User=root
WorkingDirectory=/path/to/DisciplineDojoBot
Environment="BOT_TOKEN=YOUR_TOKEN_HERE"
ExecStart=/path/to/DisciplineDojoBot/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```
3. Enable and Start the bot:
```bash
sudo systemctl daemon-reload
sudo systemctl enable dojobot
sudo systemctl start dojobot
```
4. Check logs via: `sudo journalctl -u dojobot -f`

---

## 🚂 Deploying to Railway (Free/Cheap SaaS Hosting)

Railway is excellent for hosting Telegram bots continuously.

1. **Push to GitHub:** Push this entire `DisciplineDojoBot` folder to a new private GitHub repository.
2. **Deploy on [Railway.app](https://railway.app):**
   - Click **New Project** -> **Deploy from GitHub repo**.
   - Select your repository.
3. **Environment Variables:**
   - Go to your Railway project's **Variables** tab.
   - Add a new variable: `BOT_TOKEN` and paste your token from BotFather.
4. **Active Deployment:**
   - Railway will automatically detect your `requirements.txt` and the `Procfile` (`worker: python main.py`) we included.
   - It will build the environment and run your bot 24/7 as a background worker!
