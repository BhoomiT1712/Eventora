import os
import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import URL
from app.database import Base
from app.models import User, Event, Booking
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent/".env")

TEST_DATABASE_URL=URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT")),
    database=os.getenv("TEST_DB_NAME"),

)
test_engine=create_engine(TEST_DATABASE_URL)
TestingSessionLocal=sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)
@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=test_engine)
    session=TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)