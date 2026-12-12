from fastapi import FastAPI, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User,Event,Booking
from app.schemas import UserCreate,UserLogin, EventCreate, EventUpdate
from app.security import hash_password,verify_password,create_access_token,get_current_user,get_admin_user
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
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
    events=db.query(Event).filter(
        Event.event_date >=datetime.now()
    ).all()
    return events
@app.post("/api/events", status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    existing_event=db.query(Event).filter(
        Event.event_code==event.event_code
    ).first()
    if existing_event:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )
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
    venue:str=Query(None),
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),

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
    if venue:
        query = query.filter(
            Event.venue.ilike(f"%{venue}%")
        )
    if start_date:
        query = query.filter(Event.event_date >= start_date)

    if end_date:
        query = query.filter(Event.event_date <= end_date)
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)

    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)
    return query.all()  
@app.put("/api/events/{event_id}")
def update_event(
    event_id: int,
    event: EventUpdate,
    db: Session = Depends(get_db),
    current_user:User=Depends(get_admin_user)
):
    existing_event = db.query(Event).filter(
        Event.id == event_id
    ).first()

    if not existing_event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )
    duplicate_event=db.query(Event).filter(
        Event.event_code==event.event_code,
        Event.id!=event_id
    ).first()   
    if duplicate_event:
        raise HTTPException(
            status_code=400,
            detail="Event code already exists"
        )
    existing_event.event_code=event.event_code
    existing_event.event_name = event.event_name
    existing_event.venue = event.venue
    existing_event.category = event.category
    existing_event.event_date = event.event_date
    existing_event.ticket_price = event.ticket_price
    existing_event.available_seats = event.available_seats

    db.commit()
    db.refresh(existing_event)

    return {
        "message": "Event updated successfully"
    }
@app.delete("/api/events/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    existing_event = db.query(Event).filter(
        Event.id == event_id
    ).first()
    existing_bookings = db.query(Booking).filter(
        Booking.event_id == event_id
    ).first()

    if existing_bookings:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete an event with existing bookings"
        )
    if not existing_event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    db.delete(existing_event)
    db.commit()

    return {
        "message": "Event deleted successfully"
    }
@app.post("/api/events/{event_id}/book", status_code=201)
def book_event(
    event_id: int,
    booking_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    tickets = booking_data.get("tickets")

    if not isinstance(tickets, int) or isinstance(tickets, bool) or tickets < 1:
        raise HTTPException(
            status_code=400,
            detail="Tickets must be a whole number greater than zero"
        )

    if event.event_date < datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Cannot book past events"
        )

    if tickets > event.available_seats:
        raise HTTPException(
            status_code=400,
            detail="Not enough available seats"
        )

    total_price = event.ticket_price * tickets

    new_booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        tickets=tickets,
        total_price=total_price,
        booking_date=datetime.now(),
        status="confirmed"
    )

    event.available_seats -= tickets

    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    return {
        "message": "Booking successful",
        "booking_id": new_booking.id
    }
@app.post("/api/events/{event_id}/add-seats")
def add_seats(
    event_id: int,
    seat_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    event = db.query(Event).filter(Event.id == event_id).first()

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    seats = seat_data.get("seats")

    if not isinstance(seats, int) or isinstance(seats, bool) or seats < 1:
        raise HTTPException(
            status_code=400,
            detail="Seats must be a whole number greater than zero"
        )

    event.available_seats += seats

    db.commit()
    db.refresh(event)

    return {
        "message": "Seats added successfully",
        "available_seats": event.available_seats
    }
@app.get("/api/bookings/me")
def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).all()

    return bookings
@app.post("/api/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only cancel your own bookings"
        )

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    event = db.query(Event).filter(
        Event.id == booking.event_id
    ).first()

    if event.event_date <= datetime.now():
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel booking after event has started"
        )

    booking.status = "cancelled"
    event.available_seats += booking.tickets

    db.commit()

    return {"message": "Booking cancelled successfully"}