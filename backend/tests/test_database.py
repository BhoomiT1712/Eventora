from app.database import engine
from sqlalchemy import text
from app.database import SessionLocal

def test_database_uses_mysql():
    assert engine.url.drivername == "mysql+pymysql"
    assert engine.url.database == "event_ticket_booking"
def test_database_connection():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        assert result.scalar() == 1
def test_database_session():
    session = SessionLocal()

    assert session is not None

    session.close()
def test_db_session_uses_test_database(db_session):
    assert db_session.bind.url.database=="event_ticket_booking_test"