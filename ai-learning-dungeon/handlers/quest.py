from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, CommandHandler, MessageHandler, filters, ConversationHandler
from database.db import get_user, update_xp, update_streak
from ai.claude import generate_question, generate_boss_intro, generate_feedback

ANSWERING = 0

def parse_question(raw):
    lines = raw.strip().split("\n")
    data = {"question": "", "options": [], "answer": "", "explanation": ""}
    for line in lines:
        if line.startswith("QUESTION:"):
            data["question"] = line.replace("QUESTION:", "").strip()
        elif line.startswith(("A)", "B)", "C)", "D)")):
            data["options"].append(line.strip())
        elif line.startswith("ANSWER:"):
            data["answer"] = line.replace("ANSWER:", "").strip().upper()
        elif line.startswith("EXPLANATION:"):
            data["explanation"] = line.replace("EXPLANATION:", "").strip()
    return data

async def quest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user = get_user(user_id)

    if not user:
        await update.message.reply_text("⚠️ No hero found! Type /start to create your character.")
        return ConversationHandler.END

    character_name, character_class, level, topic = user[2], user[3], user[4], user[7]

    # Boss battle every 5 levels
    if level % 5 == 0:
        boss_intro = generate_boss_intro(topic, level)
        await update.message.reply_text(f"👹 *BOSS BATTLE!*\n\n{boss_intro}", parse_mode="Markdown")

    # Update streak
    new_streak, is_new_day = update_streak(user_id)
    if is_new_day:
        bonus_xp = new_streak * 5
        streak_msg = f"🔥 *Day {new_streak} Streak!* +{bonus_xp} bonus XP!\n\n"
        if new_streak % 7 == 0:
            streak_msg = f"🌟 *{new_streak} DAY STREAK! LEGENDARY!* +{bonus_xp} bonus XP!\n\n"
        await update.message.reply_text(streak_msg, parse_mode="Markdown")
        update_xp(user_id, bonus_xp)

    await update.message.reply_text("⚔️ Generating your quest question... please wait!")

    raw = generate_question(topic, level, character_class)
    data = parse_question(raw)

    if not data["question"] or not data["options"]:
        await update.message.reply_text("⚠️ Failed to generate question. Try /quest again!")
        return ConversationHandler.END

    context.user_data["answer"] = data["answer"]
    context.user_data["explanation"] = data["explanation"]
    context.user_data["character_name"] = character_name
    context.user_data["user_id"] = user_id

    keyboard = [[opt] for opt in data["options"]]
    await update.message.reply_text(
        f"🏰 *Level {level} Quest*\n\n❓ {data['question']}",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True),
        parse_mode="Markdown"
    )
    return ANSWERING

async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_answer = update.message.text.strip()[0].upper()
    correct_answer = context.user_data.get("answer")
    explanation = context.user_data.get("explanation")
    character_name = context.user_data.get("character_name")
    user_id = context.user_data.get("user_id")

    is_correct = user_answer == correct_answer

    feedback = generate_feedback(is_correct, character_name, explanation)

    if is_correct:
        new_level, new_xp = update_xp(user_id, 30)
        await update.message.reply_text(
            f"✅ *Correct!*\n\n{feedback}\n\n"
            f"⭐ +30 XP | Level: {new_level} | XP: {new_xp}/{new_level * 100}\n\n"
            f"Type /quest for your next challenge!",
            reply_markup=ReplyKeyboardRemove(),
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            f"❌ *Wrong!* The answer was *{correct_answer}*\n\n{feedback}\n\n"
            f"📖 {explanation}\n\n"
            f"Type /quest to try again!",
            reply_markup=ReplyKeyboardRemove(),
            parse_mode="Markdown"
        )
    return ConversationHandler.END

def get_quest_handler():
    return ConversationHandler(
        entry_points=[CommandHandler("quest", quest)],
        states={
            ANSWERING: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer)],
        },
        fallbacks=[]
    )