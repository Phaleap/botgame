from telegram import Update
from telegram.ext import ContextTypes, CommandHandler
from database.db import get_user

def get_xp_bar(xp, level):
    total = level * 100
    filled = int((xp / total) * 10)
    empty = 10 - filled
    return f"[{'█' * filled}{'░' * empty}] {xp}/{total} XP"

def get_rank(level):
    if level < 5:
        return "🥉 Bronze Adventurer"
    elif level < 10:
        return "🥈 Silver Knight"
    elif level < 20:
        return "🥇 Gold Warrior"
    elif level < 30:
        return "💎 Diamond Mage"
    else:
        return "👑 Legendary Champion"

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = get_user(user_id)

    if not user:
        await update.message.reply_text("⚠️ No hero found! Type /start to create your character.")
        return

    _, username, character_name, character_class, level, xp, streak, topic, last_played = user

    xp_bar = get_xp_bar(xp, level)
    rank = get_rank(level)

    await update.message.reply_text(
        f"📊 *Hero Profile*\n\n"
        f"🧙 Name: *{character_name}*\n"
        f"⚔️ Class: {character_class}\n"
        f"📚 Topic: {topic}\n\n"
        f"🏅 Rank: {rank}\n"
        f"⭐ Level: {level}\n"
        f"📈 XP: {xp_bar}\n"
        f"🔥 Streak: {streak} days\n\n"
        f"Keep questing to level up! ⚔️",
        parse_mode="Markdown"
    )

def get_profile_handler():
    return CommandHandler("profile", profile)