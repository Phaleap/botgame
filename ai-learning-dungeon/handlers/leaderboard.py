from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from database.db import get_leaderboard

MEDALS = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]

async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    rows = get_leaderboard()

    if not rows:
        await update.message.reply_text("🏆 No heroes yet! Type /start to be the first!")
        return

    text = "🏆 *Hall of Legends*\n\n"
    for i, (name, char_class, level, xp) in enumerate(rows):
        text += f"{MEDALS[i]} *{name}* {char_class}\n"
        text += f"    ⭐ Level {level} | XP: {xp}\n\n"

    await update.message.reply_text(text, parse_mode="Markdown")

def get_leaderboard_handler():
    return CommandHandler("leaderboard", leaderboard)