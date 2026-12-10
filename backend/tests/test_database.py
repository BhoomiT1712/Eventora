from app.database import engine
from sqlalchemy import text

def test_database_uses_mysql():
    assert engine.url.drivername == "mysql+pymysql"
    assert engine.url.database == "event_ticket_booking"
def test_database_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        assert result.scalar() == 1