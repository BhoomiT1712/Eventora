"""
Migration 3 — adds conversations and chat_messages tables.
Safe to re-run: skips existing tables.
"""
from app.database import engine
from sqlalchemy import text, inspect

inspector = inspect(engine)

def table_exists(t):
    return t in inspector.get_table_names()

with engine.connect() as conn:
    if not table_exists("conversations"):
        conn.execute(text("""
            CREATE TABLE conversations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                event_id INT NOT NULL,
                customer_id INT NOT NULL,
                unread_for_admin INT NOT NULL DEFAULT 0,
                unread_for_customer INT NOT NULL DEFAULT 0,
                last_message_at DATETIME,
                FOREIGN KEY (event_id) REFERENCES events(id),
                FOREIGN KEY (customer_id) REFERENCES users(id),
                UNIQUE KEY uq_conv (event_id, customer_id)
            )
        """))
        print("Created: conversations")

    if not table_exists("chat_messages"):
        conn.execute(text("""
            CREATE TABLE chat_messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                conversation_id INT NOT NULL,
                sender_id INT NOT NULL,
                content TEXT NOT NULL,
                sent_at DATETIME NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id),
                FOREIGN KEY (sender_id) REFERENCES users(id)
            )
        """))
        print("Created: chat_messages")

    conn.commit()

print("Migration 3 complete.")
