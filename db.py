import sqlite3

conn = sqlite3.connect("db.sqlite3")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    last_claim TEXT
)
""")

conn.commit()


def get_user(user_id):
    cursor.execute("SELECT last_claim FROM users WHERE user_id=?", (user_id,))
    return cursor.fetchone()


def save_user(user_id, time):
    cursor.execute(
        "INSERT OR REPLACE INTO users (user_id, last_claim) VALUES (?, ?)",
        (user_id, time)
    )
    conn.commit()

print("DB LOADED")