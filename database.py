
import sqlite3

DATABASE_NAME = "assistant.db"


def create_table():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            assistant_reply TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_message(user_message, assistant_reply):
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO chat_history (user_message, assistant_reply)
        VALUES (?, ?)
    """, (user_message, assistant_reply))

    connection.commit()
    connection.close()


def get_history():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, user_message, assistant_reply, created_at
        FROM chat_history
        ORDER BY id ASC
    """)

    history = cursor.fetchall()
    connection.close()

    return history


def clear_history():
    connection = sqlite3.connect(DATABASE_NAME)
    cursor = connection.cursor()

    cursor.execute("DELETE FROM chat_history")

    connection.commit()
    connection.close()
