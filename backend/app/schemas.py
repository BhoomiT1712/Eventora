from pydantic import BaseModel
from datetime import datetime

class UserCreate(BaseModel):
    full_name:str
    email:str
    password:str
class UserLogin(BaseModel):
    email:str
    password:str
class EventCreate(BaseModel):
    event_code: str
    event_name: str
    venue: str
    category: str
    event_date: datetime
    ticket_price: float
    available_seats: int
class EventUpdate(BaseModel):
    event_name: str
    venue: str
    category: str
    event_date: datetime
    ticket_price: float
    available_seats: int
    event_code:str