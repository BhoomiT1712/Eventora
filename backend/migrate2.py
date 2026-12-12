"""
Migration script — run once to apply schema changes from models.py v2.

Safe to run multiple times: each ALTER is wrapped in a column-existence
check so it skips columns that are already present.

New columns
-----------
events   : address_line, city, state, pincode
messages : is_read, reply, replied_at
users    : phone, bio, avatar_url
"""

from app.database import engine
from sqlalchemy import text, inspect

inspector = inspect(engine)


def column_exists(table: str, column: str) -> bool:
    cols = [c["name"] for c in inspector.get_columns(table)]
    return column in cols


with engine.connect() as conn:

    # ------------------------------------------------------------------ #
    # events table — address columns
    # ------------------------------------------------------------------ #
    if not column_exists("events", "address_line"):
        conn.execute(text("ALTER TABLE events ADD COLUMN address_line VARCHAR(200)"))
        print("Added: events.address_line")

    if not column_exists("events", "city"):
        conn.execute(text("ALTER TABLE events ADD COLUMN city VARCHAR(100)"))
        print("Added: events.city")

    if not column_exists("events", "state"):
        conn.execute(text("ALTER TABLE events ADD COLUMN state VARCHAR(100)"))
        print("Added: events.state")

    if not column_exists("events", "pincode"):
        conn.execute(text("ALTER TABLE events ADD COLUMN pincode VARCHAR(20)"))
        print("Added: events.pincode")

    # ------------------------------------------------------------------ #
    # messages table — read/reply columns
    # ------------------------------------------------------------------ #
    if not column_exists("messages", "is_read"):
        conn.execute(text("ALTER TABLE messages ADD COLUMN is_read INT NOT NULL DEFAULT 0"))
        print("Added: messages.is_read")

    if not column_exists("messages", "reply"):
        conn.execute(text("ALTER TABLE messages ADD COLUMN reply TEXT"))
        print("Added: messages.reply")

    if not column_exists("messages", "replied_at"):
        conn.execute(text("ALTER TABLE messages ADD COLUMN replied_at DATETIME"))
        print("Added: messages.replied_at")

    # ------------------------------------------------------------------ #
    # users table — profile columns
    # ------------------------------------------------------------------ #
    if not column_exists("users", "phone"):
        conn.execute(text("ALTER TABLE users ADD COLUMN phone VARCHAR(20)"))
        print("Added: users.phone")

    if not column_exists("users", "bio"):
        conn.execute(text("ALTER TABLE users ADD COLUMN bio VARCHAR(500)"))
        print("Added: users.bio")

    if not column_exists("users", "avatar_url"):
        conn.execute(text("ALTER TABLE users ADD COLUMN avatar_url VARCHAR(500)"))
        print("Added: users.avatar_url")

    conn.commit()

print("\nMigration complete.")
