from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler, CommandHandler, MessageHandler, filters
from database.db import get_user, create_user

# Conversation states
NAME, CLASS, TOPIC = range(3)

CLASSES = ["⚔️ Warrior", "🧙 Mage", "🏹 Archer", "🛡️ Paladin"]
TOPICS = ["🐍 Python", "📐 Math", "🌍 History", "🔬 Science", "🌐 English"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    existing = get_user(user_id)

    if existing:
        await update.message.reply_text(
            f"⚔️ Welcome back, *{existing[2]}* the {existing[3]}!\n"
            f"📊 Level: {existing[4]} | XP: {existing[5]}\n\n"
            f"Type /quest to continue your adventure!",
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    await update.message.reply_text(
        "⚔️ *Welcome to AI Learning Dungeon!* 🏰\n\n"
        "You are about to embark on an epic quest where knowledge is your weapon!\n\n"
        "First, what is your hero's name?",
        parse_mode="Markdown"
    )
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["character_name"] = update.message.text

    keyboard = [[c] for c in CLASSES]
    await update.message.reply_text(
        f"🎉 Excellent, *{update.message.text}*!\n\nNow choose your class:",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True),
        parse_mode="Markdown"
    )
    return CLASS

async def get_class(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["character_class"] = update.message.text

    keyboard = [[t] for t in TOPICS]
    await update.message.reply_text(
        f"💪 A fine choice! Now choose your learning topic:",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
    )
    return TOPIC

async def get_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    character_name = context.user_data["character_name"]
    character_class = context.user_data["character_class"]
    topic = update.message.text

    create_user(user.id, user.username, character_name, character_class, topic)

    await update.message.reply_text(
        f"🏰 *Your Adventure Begins!*\n\n"
        f"Hero: *{character_name}*\n"
        f"Class: {character_class}\n"
        f"Topic: {topic}\n"
        f"Level: 1 | XP: 0/100\n\n"
        f"Type /quest to start your first quest! ⚔️",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown"
    )
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Quest cancelled. Type /start to begin again!")
    return ConversationHandler.END

def get_start_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            CLASS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_class)],
            TOPIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_topic)],
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )