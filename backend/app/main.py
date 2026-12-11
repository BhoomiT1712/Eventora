from fastapi import FastAPI, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User,Event
from app.schemas import UserCreate,UserLogin, EventCreate
from app.security import hash_password,verify_password,create_access_token


app = FastAPI()
@app.get("/")
def root():
    return {
        "message": "Event Ticket Booking System API is running"
    }
@app.post("/api/auth/register",status_code=201)

def register_user(user:UserCreate,db:Session=Depends(get_db)):
    existing_user=db.query(User).filter(
        User.email==user.email
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    new_user=User(
        full_name=user.full_name,
        email=user.email,
        hashed_password=hash_password(user.password),
        role='customer'
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return{
        "message":"User Registered Successfully",
        "user_id":new_user.id
    }
@app.post("/api/auth/login")
def login_user(user: UserLogin, db:Session=Depends(get_db)):
    existing_user=db.query(User).filter(
        User.email==user.email
    ).first()
    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    if not verify_password(user.password, existing_user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    access_token=create_access_token(
        data={"sub": existing_user.email}
    )
    return{
        "access_token":access_token,
        "token_type":"bearer"
    }

@app.get("/api/events")

def get_events(db:Session=Depends(get_db)):
    events=db.query(Event).all()
    return events
@app.post("/api/events", status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db)):

    new_event = Event(
        event_code=event.event_code,
        event_name=event.event_name,
        venue=event.venue,
        category=event.category,
        event_date=event.event_date,
        ticket_price=event.ticket_price,
        available_seats=event.available_seats
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return {
        "message": "Event created successfully",
        "event_id": new_event.id
    }
@app.get("/api/events/search")
def search_events(
    event_name: str = Query(None),
    category:str=Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Event)

    if event_name:
        query = query.filter(
            Event.event_name.ilike(f"%{event_name}%")
        )
    if category:
        query=query.filter(
            Event.category.ilike(f"%{category}%")
        )

    return query.all()  