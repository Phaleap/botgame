import sqlite3
from datetime import date

def init_db():
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            character_name TEXT,
            character_class TEXT,
            level INTEGER DEFAULT 1,
            xp INTEGER DEFAULT 0,
            streak INTEGER DEFAULT 0,
            topic TEXT,
            last_played TEXT DEFAULT NULL
        )
    """)

    # Add last_played column if it doesn't exist yet
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN last_played TEXT DEFAULT NULL")
        conn.commit()
    except:
        pass

    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_user(user_id, username, character_name, character_class, topic):
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (user_id, username, character_name, character_class, topic)
        VALUES (?, ?, ?, ?, ?)
    """, (user_id, username, character_name, character_class, topic))
    conn.commit()
    conn.close()

def update_xp(user_id, xp_gained):
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()
    cursor.execute("SELECT xp, level FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    new_xp = row[0] + xp_gained
    new_level = row[1]

    if new_xp >= new_level * 100:
        new_xp -= new_level * 100
        new_level += 1

    cursor.execute("UPDATE users SET xp = ?, level = ? WHERE user_id = ?",
                   (new_xp, new_level, user_id))
    conn.commit()
    conn.close()
    return new_level, new_xp

def get_leaderboard():
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT character_name, character_class, level, xp 
        FROM users 
        ORDER BY level DESC, xp DESC 
        LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_last_played(user_id):
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()
    cursor.execute("SELECT last_played FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None

def update_streak(user_id):
    conn = sqlite3.connect("dungeon.db")
    cursor = conn.cursor()
    today = str(date.today())

    cursor.execute("SELECT streak, last_played FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    streak, last_played = row

    if last_played == today:
        conn.close()
        return streak, False  # already played today

    from datetime import timedelta
    yesterday = str(date.today() - timedelta(days=1))

    if last_played == yesterday:
        new_streak = streak + 1  # continuing streak
    else:
        new_streak = 1  # streak reset

    cursor.execute("UPDATE users SET streak = ?, last_played = ? WHERE user_id = ?",
                   (new_streak, today, user_id))
    conn.commit()
    conn.close()
    return new_streak, True  # new day played