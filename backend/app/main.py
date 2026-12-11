from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User,Event
from app.schemas import UserCreate,UserLogin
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