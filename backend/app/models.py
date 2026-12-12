import random
import string
from sqlalchemy import Column, Integer, String, DateTime, Numeric, ForeignKey, Text, Float
from app.database import Base
from sqlalchemy.orm import relationship


def generate_event_code():
    digits = ''.join(random.choices(string.digits, k=6))
    return f"EVT{digits}"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="customer")
    phone = Column(String(20), nullable=True)
    bio = Column(String(500), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    bookings = relationship("Booking", back_populates="user")
    messages_sent = relationship("Message", back_populates="sender")
    conversations = relationship("Conversation", back_populates="customer", foreign_keys="Conversation.customer_id")
    chat_messages = relationship("ChatMessage", back_populates="sender")


class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(50), unique=True, nullable=False)
    event_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    venue = Column(String(100), nullable=False)
    category = Column(String(100), nullable=False)
    event_date = Column(DateTime, nullable=False)
    ticket_price = Column(Numeric(10, 2), nullable=False)
    available_seats = Column(Integer, nullable=False)
    image_url = Column(String(500), nullable=True)
    admin_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    address_line = Column(String(200), nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    pincode = Column(String(20), nullable=True)
    bookings = relationship("Booking", back_populates="event")
    messages = relationship("Message", back_populates="event")
    conversations = relationship("Conversation", back_populates="event")


class Booking(Base):
    __tablename__ = "bookings"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    tickets = Column(Integer, nullable=False)
    base_price = Column(Numeric(10, 2), nullable=False)
    gst_amount = Column(Numeric(10, 2), nullable=False, default=0)
    platform_fee = Column(Numeric(10, 2), nullable=False, default=0)
    discount_amount = Column(Numeric(10, 2), nullable=False, default=0)
    total_price = Column(Numeric(10, 2), nullable=False)
    coupon_code = Column(String(50), nullable=True)
    booking_date = Column(DateTime, nullable=False)
    status = Column(String(50), nullable=False, default="confirmed")
    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")


class CouponCode(Base):
    __tablename__ = "coupon_codes"
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False)
    discount_percent = Column(Float, nullable=False)
    is_active = Column(Integer, nullable=False, default=1)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)


# Legacy message model (kept for backward compat — superseded by Conversation/ChatMessage)
class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    sent_at = Column(DateTime, nullable=False)
    is_read = Column(Integer, nullable=False, default=0)
    reply = Column(Text, nullable=True)
    replied_at = Column(DateTime, nullable=True)
    sender = relationship("User", back_populates="messages_sent")
    event = relationship("Event", back_populates="messages")


class Conversation(Base):
    """One conversation per (customer, event) pair."""
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    # 1 = there are unread messages for that party
    unread_for_admin = Column(Integer, nullable=False, default=0)
    unread_for_customer = Column(Integer, nullable=False, default=0)
    last_message_at = Column(DateTime, nullable=True)
    event = relationship("Event", back_populates="conversations")
    customer = relationship("User", back_populates="conversations", foreign_keys=[customer_id])
    chat_messages = relationship("ChatMessage", back_populates="conversation", order_by="ChatMessage.sent_at")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    sent_at = Column(DateTime, nullable=False)
    conversation = relationship("Conversation", back_populates="chat_messages")
    sender = relationship("User", back_populates="chat_messages")
