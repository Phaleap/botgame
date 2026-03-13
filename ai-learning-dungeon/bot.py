from telegram.ext import ApplicationBuilder
from config import TELEGRAM_TOKEN
from database.db import init_db
from handlers.start import get_start_handler
from handlers.quest import get_quest_handler
from handlers.profile import get_profile_handler
from handlers.leaderboard import get_leaderboard_handler  # 👈 add this

def main():
    print("🏰 AI Learning Dungeon is starting...")
    
    init_db()
    
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(get_start_handler())
    app.add_handler(get_quest_handler())
    app.add_handler(get_profile_handler())
    app.add_handler(get_leaderboard_handler())  # 👈 add this
    
    print("✅ Bot is running! Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()