from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def generate_question(topic, level, character_class):
    prompt = f"""You are a dungeon master for an educational RPG game.
Generate a quiz question for a level {level} {character_class} learning about {topic}.

Format your response EXACTLY like this:
QUESTION: (your question here)
A) (option A)
B) (option B)
C) (option C)
D) (option D)
ANSWER: (correct letter only, e.g. A)
EXPLANATION: (brief fun explanation in dungeon/RPG style)

Make it challenging but fair for level {level}. Keep it engaging and fun!"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024
    )
    return response.choices[0].message.content

def generate_boss_intro(topic, level):
    prompt = f"""You are a dungeon master. A level {level} boss appears for a quiz battle about {topic}.
Write a dramatic 2-sentence boss introduction in RPG style. Make it epic and fun!"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=256
    )
    return response.choices[0].message.content

def generate_feedback(correct, character_name, explanation):
    if correct:
        prompt = f"Give a short epic congratulation message to {character_name} for answering correctly in an RPG dungeon game. One sentence, fun and motivating!"
    else:
        prompt = f"Give a short encouraging message to {character_name} for answering incorrectly in an RPG dungeon game. One sentence, keep their spirits up! The correct explanation: {explanation}"

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=150
    )
    return response.choices[0].message.content