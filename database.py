import sqlite3

def create_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            ism TEXT,
            familiya TEXT,
            yosh INTEGER,
            telefon_raqam TEXT,
            login TEXT,
            parol TEXT
        )
    """)
    conn.commit()
    conn.close()


def insert_user(chat_id, ism, familiya, yosh, telefon_raqam, login, parol):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO users (chat_id, ism, familiya, yosh, telefon_raqam, login, parol)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (chat_id, ism, familiya, yosh, telefon_raqam, login, parol))
    conn.commit()
    conn.close()


def filter_users_start(letter: str):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE ism LIKE ?", (letter + "%",))
    rows = c.fetchall()
    conn.close()
    return rows


def filter_users_end(letter: str):
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE ism LIKE ?", ("%" + letter,))
    rows = c.fetchall()
    conn.close()
    return rows
