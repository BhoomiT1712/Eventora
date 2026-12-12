from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional
from decimal import Decimal


class UserCreate(BaseModel):
    full_name: str
    email: str
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserProfileUpdate(BaseModel):
    full_name: str
    phone: Optional[str] = None
    


class EventCreate(BaseModel):
    event_name: str
    description: Optional[str] = None
    venue: str
    address_line: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    category: str
    event_date: datetime
    ticket_price: Decimal
    available_seats: int
    image_url: Optional[str] = None

    @field_validator("event_date")
    @classmethod
    def validate_event_date(cls, value):
        if value < datetime.now():
            raise ValueError("Please select today or a future date for the event")
        return value

    @field_validator("ticket_price")
    @classmethod
    def validate_ticket_price(cls, value):
        if value <= 0:
            raise ValueError("Ticket price must be greater than zero")
        return value

    @field_validator("available_seats")
    @classmethod
    def validate_available_seats(cls, value):
        if value < 1:
            raise ValueError("Available seats must be at least 1")
        return value


class EventUpdate(BaseModel):
    event_name: str
    description: Optional[str] = None
    venue: str
    address_line: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    category: str
    event_date: datetime
    ticket_price: Decimal
    available_seats: int
    image_url: Optional[str] = None

    @field_validator("event_date")
    @classmethod
    def validate_event_date(cls, value):
        if value < datetime.now():
            raise ValueError("Please select today or a future date for the event")
        return value

    @field_validator("ticket_price")
    @classmethod
    def validate_ticket_price(cls, value):
        if value <= 0:
            raise ValueError("Ticket price must be greater than zero")
        return value


class BookingCreate(BaseModel):
    tickets: int
    coupon_code: Optional[str] = None

    @field_validator("tickets")
    @classmethod
    def validate_tickets(cls, value):
        if value < 1:
            raise ValueError("Number of tickets must be at least 1")
        return value


class CouponCreate(BaseModel):
    code: str
    discount_percent: float

    @field_validator("discount_percent")
    @classmethod
    def validate_discount(cls, value):
        if value <= 0 or value > 100:
            raise ValueError("Discount percent must be between 1 and 100")
        return value


class MessageCreate(BaseModel):
    content: str


class MessageReply(BaseModel):
    reply: str
