"""
Migration script — run once to apply schema changes.

Safe to run multiple times: each ALTER is wrapped in a check so it skips
columns / tables that already exist.
"""

from app.database import engine, Base
from app.models import CouponCode, Message  # noqa: ensure models are imported
from sqlalchemy import text, inspect

inspector = inspect(engine)

def column_exists(table: str, column: str) -> bool:
    cols = [c["name"] for c in inspector.get_columns(table)]
    return column in cols

def table_exists(table: str) -> bool:
    return table in inspector.get_table_names()

with engine.connect() as conn:
    # ------------------------------------------------------------------ #
    # events table — new columns
    # ------------------------------------------------------------------ #
    if not column_exists("events", "description"):
        conn.execute(text("ALTER TABLE events ADD COLUMN description TEXT"))
        print("Added: events.description")

    if not column_exists("events", "image_url"):
        conn.execute(text("ALTER TABLE events ADD COLUMN image_url VARCHAR(500)"))
        print("Added: events.image_url")

    if not column_exists("events", "admin_id"):
        conn.execute(text("ALTER TABLE events ADD COLUMN admin_id INT, ADD FOREIGN KEY (admin_id) REFERENCES users(id)"))
        print("Added: events.admin_id")

    # Remove event_code from EventCreate — the column already exists, just ensure it stays
    # (no change needed for existing event_code column)

    # ------------------------------------------------------------------ #
    # bookings table — price breakdown columns
    # ------------------------------------------------------------------ #
    if not column_exists("bookings", "base_price"):
        conn.execute(text("ALTER TABLE bookings ADD COLUMN base_price DECIMAL(10,2) NOT NULL DEFAULT 0"))
        print("Added: bookings.base_price")
        # Back-fill from existing total_price (approximation — no tax was applied before)
        conn.execute(text("UPDATE bookings SET base_price = total_price"))
        print("Back-filled: bookings.base_price from total_price")

    if not column_exists("bookings", "gst_amount"):
        conn.execute(text("ALTER TABLE bookings ADD COLUMN gst_amount DECIMAL(10,2) NOT NULL DEFAULT 0"))
        print("Added: bookings.gst_amount")

    if not column_exists("bookings", "platform_fee"):
        conn.execute(text("ALTER TABLE bookings ADD COLUMN platform_fee DECIMAL(10,2) NOT NULL DEFAULT 0"))
        print("Added: bookings.platform_fee")

    if not column_exists("bookings", "discount_amount"):
        conn.execute(text("ALTER TABLE bookings ADD COLUMN discount_amount DECIMAL(10,2) NOT NULL DEFAULT 0"))
        print("Added: bookings.discount_amount")

    if not column_exists("bookings", "coupon_code"):
        conn.execute(text("ALTER TABLE bookings ADD COLUMN coupon_code VARCHAR(50)"))
        print("Added: bookings.coupon_code")

    # ------------------------------------------------------------------ #
    # New tables
    # ------------------------------------------------------------------ #
    if not table_exists("coupon_codes"):
        conn.execute(text("""
            CREATE TABLE coupon_codes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                code VARCHAR(50) NOT NULL UNIQUE,
                discount_percent FLOAT NOT NULL,
                is_active INT NOT NULL DEFAULT 1,
                created_by INT NOT NULL,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
        """))
        print("Created table: coupon_codes")

    if not table_exists("messages"):
        conn.execute(text("""
            CREATE TABLE messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                event_id INT NOT NULL,
                sender_id INT NOT NULL,
                content TEXT NOT NULL,
                sent_at DATETIME NOT NULL,
                FOREIGN KEY (event_id) REFERENCES events(id),
                FOREIGN KEY (sender_id) REFERENCES users(id)
            )
        """))
        print("Created table: messages")

    conn.commit()

print("\nMigration complete.")
