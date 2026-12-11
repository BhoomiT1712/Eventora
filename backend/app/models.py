from sqlalchemy import Column, Integer, String, DateTime, Numeric
from app.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="customer")
class Event(Base):
    __tablename__="events"
    id=Column(Integer,primary_key=True,index=True)
    event_code=Column(String(50),unique=True,nullable=False)
    event_name=Column(String(100),nullable=False)
    venue=Column(String(100),nullable=False)
    category=Column(String(100),nullable=False)
    event_date=Column(DateTime,nullable=False)
    ticket_price=Column(Numeric(10,2),nullable=False)
    available_seats=Column(Integer,nullable=False)