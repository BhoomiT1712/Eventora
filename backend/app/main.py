import os
import shutil
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from typing import Optional
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from app.database import get_db, SessionLocal
from app.models import User, Event, Booking, CouponCode, Message, Conversation, ChatMessage, generate_event_code
from app.schemas import (
    UserCreate, UserLogin, UserProfileUpdate,
    EventCreate, EventUpdate,
    BookingCreate, CouponCreate, MessageCreate, MessageReply
)
from app.security import (
    hash_password, verify_password, create_access_token,
    get_current_user, get_admin_user
)

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
GST_RATE = Decimal("0.18")
PLATFORM_FEE_RATE = Decimal("0.02")

MAIL_FROM = os.getenv("MAIL_FROM", "")
MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
MAIL_FROM_NAME = os.getenv("MAIL_FROM_NAME", "Eventora")

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
app = FastAPI()
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")
@app.get("/check-uploads")
def check_uploads():
    return {
        "upload_directory": str(UPLOAD_DIR),
        "directory_exists": os.path.exists(UPLOAD_DIR),
        "files": os.listdir(UPLOAD_DIR) if os.path.exists(UPLOAD_DIR) else []
    }

FRONTEND_URLS = os.getenv("FRONTEND_URL", "")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if FRONTEND_URLS:
    allowed_origins.extend(
        url.strip() for url in FRONTEND_URLS.split(",") if url.strip()
    )

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Email helper
# ---------------------------------------------------------------------------
def _send_email(to_email: str, subject: str, html_body: str):
    """Send an email via Gmail SMTP. Silently skips if credentials not set."""
    if not MAIL_FROM or MAIL_FROM == "your_gmail@gmail.com":
        return
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{MAIL_FROM_NAME} <{MAIL_FROM}>"
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(MAIL_FROM, MAIL_PASSWORD)
            server.sendmail(MAIL_FROM, to_email, msg.as_string())
    except Exception as e:
      
      print (e)

          # don't crash the app if email fails


def _reminder_job():
    """
    Runs daily. Emails every customer whose confirmed booking event is tomorrow.
    Also emails about cancelled bookings from today and upcoming events next day.
    """
    db = SessionLocal()
    try:
        tomorrow_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        tomorrow_end = tomorrow_start + timedelta(days=1)

        bookings = db.query(Booking).filter(
            Booking.status == "confirmed"
        ).all()

        for booking in bookings:
            event = booking.event
            if tomorrow_start <= event.event_date < tomorrow_end:
                user = booking.user
                subject = f"Reminder: {event.event_name} is tomorrow!"
                html = f"""
                <h2>Hi {user.full_name},</h2>
                <p>Your event <strong>{event.event_name}</strong> is <strong>tomorrow</strong>!</p>
                <ul>
                  <li><strong>Venue:</strong> {event.venue}</li>
                  <li><strong>Date &amp; Time:</strong> {event.event_date.strftime('%d %b %Y, %I:%M %p')}</li>
                  <li><strong>Tickets:</strong> {booking.tickets}</li>
                  <li><strong>Total Paid:</strong> ₹{float(booking.total_price):.2f}</li>
                </ul>
                <p>See you there! — <em>Eventora</em></p>
                """
                _send_email(user.email, subject, html)
    finally:
        db.close()


# Start scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(_reminder_job, "cron", hour=8, minute=0)  # runs at 8 AM every day
scheduler.start()


# ---------------------------------------------------------------------------
# Root
# ---------------------------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Event Ticket Booking System API is running"}


# ---------------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------------
@app.post("/api/auth/register", status_code=201)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    new_user = User(
        full_name=user.full_name,
        email=user.email,
        hashed_password=hash_password(user.password),
        role="customer"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "User registered successfully", "user_id": new_user.id}


@app.post("/api/auth/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    if not existing_user or not verify_password(user.password, existing_user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(data={"sub": existing_user.email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": existing_user.role,
        "full_name": existing_user.full_name,
        "user_id": existing_user.id,
    }


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------
@app.get("/api/profile/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "phone": current_user.phone,
       
        "avatar_url": current_user.avatar_url,
        "role": current_user.role,
    }


@app.put("/api/profile/me")
def update_my_profile(
    data: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    current_user.full_name = data.full_name
    current_user.phone = data.phone
  
    db.commit()
    db.refresh(current_user)
    return {"message": "Profile updated successfully"}


@app.post("/api/profile/avatar")
def upload_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    allowed = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, and WEBP images are allowed")
    suffix = Path(file.filename).suffix
    filename = f"avatar_{current_user.id}{suffix}"
    dest = UPLOAD_DIR / filename
    with dest.open("wb") as buf:
        shutil.copyfileobj(file.file, buf)
    current_user.avatar_url = f"/uploads/{filename}"
    db.commit()
    return {"avatar_url": current_user.avatar_url}


# ---------------------------------------------------------------------------
# Events — public
# ---------------------------------------------------------------------------
@app.get("/api/events")
def get_events(db: Session = Depends(get_db)):
    events = db.query(Event).filter(Event.event_date >= datetime.now()).all()
    return [_format_event(e) for e in events]


@app.get("/api/events/search")
def search_events(
    event_name: str = Query(None),
    category: str = Query(None),
    venue: str = Query(None),
    start_date: datetime = Query(None),
    end_date: datetime = Query(None),
    min_price: float = Query(None),
    max_price: float = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(Event).filter(Event.event_date >= datetime.now())
    if event_name:
        query = query.filter(Event.event_name.ilike(f"%{event_name}%"))
    if category:
        query = query.filter(Event.category.ilike(f"%{category}%"))
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue}%"))
    if start_date:
        query = query.filter(Event.event_date >= start_date)
    if end_date:
        query = query.filter(Event.event_date <= end_date)
    if min_price is not None:
        query = query.filter(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.filter(Event.ticket_price <= max_price)
    return [_format_event(e) for e in query.all()]


@app.get("/api/events/{event_id}")
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return _format_event(event)


# ---------------------------------------------------------------------------
# Events — admin
# ---------------------------------------------------------------------------
@app.get("/api/admin/events")
def get_all_events(db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    events = db.query(Event).order_by(Event.event_date.desc()).all()
    return [
        {
            **_format_event(e),
            "has_bookings": db.query(Booking).filter(Booking.event_id == e.id).first() is not None
        }
        for e in events
    ]


@app.post("/api/events", status_code=201)
def create_event(event: EventCreate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    for _ in range(10):
        code = generate_event_code()
        if not db.query(Event).filter(Event.event_code == code).first():
            break
    else:
        raise HTTPException(status_code=500, detail="Could not generate a unique event code")

    new_event = Event(
        event_code=code,
        event_name=event.event_name,
        description=event.description,
        venue=event.venue,
        address_line=event.address_line,
        city=event.city,
        state=event.state,
        pincode=event.pincode,
        category=event.category,
        event_date=event.event_date,
        ticket_price=event.ticket_price,
        available_seats=event.available_seats,
        image_url=event.image_url,
        admin_id=current_user.id
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return {"message": "Event created successfully", "event_id": new_event.id}


@app.post("/api/events/{event_id}/upload-image")
def upload_event_image(
    event_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    allowed = {"image/jpeg", "image/png", "image/gif", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, GIF, and WEBP images are allowed")
    suffix = Path(file.filename).suffix
    filename = f"event_{event_id}{suffix}"
    dest = UPLOAD_DIR / filename
    with dest.open("wb") as buf:
        shutil.copyfileobj(file.file, buf)
    event.image_url = f"/uploads/{filename}"
    db.commit()
    return {"message": "Image uploaded", "image_url": event.image_url}


@app.put("/api/events/{event_id}")
def update_event(event_id: int, event: EventUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    existing = db.query(Event).filter(Event.id == event_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Event not found")
    existing.event_name = event.event_name
    existing.description = event.description
    existing.venue = event.venue
    existing.address_line = event.address_line
    existing.city = event.city
    existing.state = event.state
    existing.pincode = event.pincode
    existing.category = event.category
    existing.event_date = event.event_date
    existing.ticket_price = event.ticket_price
    existing.available_seats = event.available_seats
    if event.image_url is not None:
        existing.image_url = event.image_url
    db.commit()
    db.refresh(existing)
    return {"message": "Event updated successfully"}


@app.delete("/api/events/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    existing = db.query(Event).filter(Event.id == event_id).first()
    if not existing:
        raise HTTPException(status_code=404, detail="Event not found")
    if db.query(Booking).filter(Booking.event_id == event_id).first():
        raise HTTPException(status_code=400, detail="Cannot delete an event with existing bookings")
    db.delete(existing)
    db.commit()
    return {"message": "Event deleted successfully"}


@app.post("/api/events/{event_id}/add-seats")
def add_seats(event_id: int, seat_data: dict, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    seats = seat_data.get("seats")
    if not isinstance(seats, int) or isinstance(seats, bool) or seats < 1:
        raise HTTPException(status_code=400, detail="Seats must be a whole number greater than zero")
    event.available_seats += seats
    db.commit()
    db.refresh(event)
    return {"message": "Seats added successfully", "available_seats": event.available_seats}


# ---------------------------------------------------------------------------
# Bookings
# ---------------------------------------------------------------------------
@app.post("/api/events/{event_id}/book", status_code=201)
def book_event(event_id: int, booking_data: BookingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if event.event_date < datetime.now():
        raise HTTPException(status_code=400, detail="Cannot book past events")
    if booking_data.tickets > event.available_seats:
        raise HTTPException(status_code=400, detail="Not enough available seats")

    unit_price = Decimal(str(event.ticket_price))
    base_price = (unit_price * booking_data.tickets).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    discount_amount = Decimal("0.00")
    applied_coupon = None

    if booking_data.coupon_code:
        coupon = db.query(CouponCode).filter(
            CouponCode.code == booking_data.coupon_code.strip().upper(),
            CouponCode.is_active == 1
        ).first()
        if not coupon:
            raise HTTPException(status_code=400, detail="Invalid or expired coupon code")
        discount_amount = (base_price * Decimal(str(coupon.discount_percent)) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        applied_coupon = coupon.code

    discounted_base = base_price - discount_amount
    gst_amount = (discounted_base * GST_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    platform_fee = (discounted_base * PLATFORM_FEE_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total_price = discounted_base + gst_amount + platform_fee

    new_booking = Booking(
        user_id=current_user.id,
        event_id=event.id,
        tickets=booking_data.tickets,
        base_price=base_price,
        gst_amount=gst_amount,
        platform_fee=platform_fee,
        discount_amount=discount_amount,
        total_price=total_price,
        coupon_code=applied_coupon,
        booking_date=datetime.now(),
        status="confirmed"
    )
    event.available_seats -= booking_data.tickets
    db.add(new_booking)
    db.commit()
    db.refresh(new_booking)

    # Send confirmation email
    subject = f"Booking Confirmed — {event.event_name}"
    html = f"""
    <h2>Hi {current_user.full_name},</h2>
    <p>Your booking for <strong>{event.event_name}</strong> is confirmed!</p>
    <ul>
      <li><strong>Date &amp; Time:</strong> {event.event_date.strftime('%d %b %Y, %I:%M %p')}</li>
      <li><strong>Venue:</strong> {event.venue}</li>
      <li><strong>Tickets:</strong> {booking_data.tickets}</li>
      <li><strong>Total Paid:</strong> ₹{float(total_price):.2f}</li>
      {'<li><strong>Coupon Applied:</strong> ' + applied_coupon + '</li>' if applied_coupon else ''}
    </ul>
    <p>Thank you for booking with Eventora!</p>
    """
    _send_email(current_user.email, subject, html)

    return {
        "message": "Booking successful",
        "booking_id": new_booking.id,
        "price_breakdown": {
            "base_price": float(base_price),
            "discount_amount": float(discount_amount),
            "gst_18_percent": float(gst_amount),
            "platform_fee_2_percent": float(platform_fee),
            "total_amount": float(total_price)
        }
    }


@app.get("/api/bookings/me")
def get_my_bookings(
    filter: str = Query("all"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Booking).filter(Booking.user_id == current_user.id)
    now = datetime.now()

    if filter in ("upcoming", "attended"):
        query = query.filter(Booking.status == "confirmed")
    elif filter == "cancelled":
        query = query.filter(Booking.status == "cancelled")

    bookings = query.all()
    result = []
    for b in bookings:
        past = b.event.event_date < now
        if filter == "upcoming" and past:
            continue
        if filter == "attended" and not past:
            continue
        result.append({
            "id": b.id,
            "event_id": b.event.id,
            "event_name": b.event.event_name,
            "venue": b.event.venue,
            "city": b.event.city,
            "category": b.event.category,
            "event_date": b.event.event_date,
            "image_url": _format_image_url(b.event.image_url),            "tickets": b.tickets,
            "base_price": float(b.base_price),
            "discount_amount": float(b.discount_amount),
            "gst_amount": float(b.gst_amount),
            "platform_fee": float(b.platform_fee),
            "total_price": float(b.total_price),
            "coupon_code": b.coupon_code,
            "booking_date": b.booking_date,
            "status": b.status
        })
    return result


@app.post("/api/bookings/{booking_id}/cancel")
def cancel_booking(booking_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Booking is already cancelled")
    event = db.query(Event).filter(Event.id == booking.event_id).first()
    if event.event_date <= datetime.now():
        raise HTTPException(status_code=400, detail="Cannot cancel after the event has started")
    booking.status = "cancelled"
    event.available_seats += booking.tickets
    db.commit()

    # Send cancellation email
    subject = f"Booking Cancelled — {event.event_name}"
    html = f"""
    <h2>Hi {current_user.full_name},</h2>
    <p>Your booking for <strong>{event.event_name}</strong> on {event.event_date.strftime('%d %b %Y')} has been cancelled.</p>
    <p>If this was a mistake, you can rebook on Eventora.</p>
    """
    _send_email(current_user.email, subject, html)

    return {"message": "Booking cancelled successfully"}


# ---------------------------------------------------------------------------
# Price preview
# ---------------------------------------------------------------------------
@app.post("/api/events/{event_id}/price-preview")
def price_preview(event_id: int, booking_data: BookingCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    unit_price = Decimal(str(event.ticket_price))
    base_price = (unit_price * booking_data.tickets).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    discount_amount = Decimal("0.00")
    coupon_valid = False
    coupon_error = None

    if booking_data.coupon_code:
        coupon = db.query(CouponCode).filter(
            CouponCode.code == booking_data.coupon_code.strip().upper(),
            CouponCode.is_active == 1
        ).first()
        if coupon:
            discount_amount = (base_price * Decimal(str(coupon.discount_percent)) / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            coupon_valid = True
        else:
            coupon_error = "Invalid or expired coupon code"

    discounted_base = base_price - discount_amount
    gst_amount = (discounted_base * GST_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    platform_fee = (discounted_base * PLATFORM_FEE_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total_price = discounted_base + gst_amount + platform_fee

    return {
        "base_price": float(base_price),
        "discount_amount": float(discount_amount),
        "coupon_valid": coupon_valid,
        "coupon_error": coupon_error,
        "gst_18_percent": float(gst_amount),
        "platform_fee_2_percent": float(platform_fee),
        "total_amount": float(total_price)
    }


# ---------------------------------------------------------------------------
# Coupon codes
# ---------------------------------------------------------------------------
@app.post("/api/coupons", status_code=201)
def create_coupon(coupon: CouponCreate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    code = coupon.code.strip().upper()
    if db.query(CouponCode).filter(CouponCode.code == code).first():
        raise HTTPException(status_code=400, detail="Coupon code already exists")
    new_coupon = CouponCode(code=code, discount_percent=coupon.discount_percent, is_active=1, created_by=current_user.id)
    db.add(new_coupon)
    db.commit()
    db.refresh(new_coupon)
    return {"message": "Coupon created successfully", "coupon_id": new_coupon.id}


@app.get("/api/coupons")
def list_coupons(db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    return [{"id": c.id, "code": c.code, "discount_percent": c.discount_percent, "is_active": bool(c.is_active)} for c in db.query(CouponCode).all()]


@app.patch("/api/coupons/{coupon_id}/toggle")
def toggle_coupon(coupon_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    coupon = db.query(CouponCode).filter(CouponCode.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
    coupon.is_active = 0 if coupon.is_active else 1
    db.commit()
    return {"message": "Coupon updated", "is_active": bool(coupon.is_active)}


@app.delete("/api/coupons/{coupon_id}")
def delete_coupon(coupon_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    coupon = db.query(CouponCode).filter(CouponCode.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
    db.delete(coupon)
    db.commit()
    return {"message": "Coupon deleted successfully"}


# ---------------------------------------------------------------------------
# Messages
# ---------------------------------------------------------------------------
@app.post("/api/events/{event_id}/messages", status_code=201)
def send_message(event_id: int, message_data: MessageCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if not message_data.content.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    msg = Message(event_id=event_id, sender_id=current_user.id, content=message_data.content.strip(), sent_at=datetime.now(), is_read=0)
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"message": "Message sent successfully", "message_id": msg.id}


@app.get("/api/events/{event_id}/messages")
def get_messages(event_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    if current_user.role == "admin":
        messages = db.query(Message).filter(Message.event_id == event_id).order_by(Message.sent_at).all()
    else:
        messages = db.query(Message).filter(Message.event_id == event_id, Message.sender_id == current_user.id).order_by(Message.sent_at).all()
        # Mark as read when customer views
        for m in messages:
            if m.reply and not m.is_read:
                m.is_read = 1
        db.commit()

    return [_format_message(m) for m in messages]


@app.post("/api/messages/{message_id}/reply")
def reply_to_message(message_id: int, reply_data: MessageReply, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    msg = db.query(Message).filter(Message.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.reply = reply_data.reply.strip()
    msg.replied_at = datetime.now()
    msg.is_read = 0  # mark unread for customer to see
    db.commit()
    db.refresh(msg)
    return {"message": "Reply sent"}


@app.patch("/api/messages/{message_id}/read")
def mark_message_read(message_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    msg = db.query(Message).filter(Message.id == message_id).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.is_read = 1
    db.commit()
    return {"message": "Marked as read"}


@app.get("/api/messages/unread-count")
def unread_count(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    For customers: unread = messages where admin replied but customer hasn't seen yet (is_read=0).
    For admins: unread = customer messages that have no reply yet.
    """
    if current_user.role == "admin":
        count = db.query(Message).filter(Message.reply == None).count()
    else:
        count = db.query(Message).filter(
            Message.sender_id == current_user.id,
            Message.reply != None,
            Message.is_read == 0
        ).count()
    return {"unread_count": count}


# My messages (customer — across all events)
@app.get("/api/messages/me")
def get_my_messages(
    filter: str = Query("all"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Message).filter(Message.sender_id == current_user.id).order_by(Message.sent_at.desc())
    if filter == "unread":
        query = query.filter(Message.reply != None, Message.is_read == 0)
    messages = query.all()
    # Mark all fetched as read when viewing "all"
    if filter == "all":
        for m in messages:
            if m.reply and not m.is_read:
                m.is_read = 1
        db.commit()
    return [_format_message(m) for m in messages]


# ---------------------------------------------------------------------------
# Chat (WhatsApp-style conversations)
# ---------------------------------------------------------------------------

def _get_or_create_conversation(event_id: int, customer_id: int, db: Session) -> Conversation:
    conv = db.query(Conversation).filter(
        Conversation.event_id == event_id,
        Conversation.customer_id == customer_id
    ).first()
    if not conv:
        conv = Conversation(event_id=event_id, customer_id=customer_id)
        db.add(conv)
        db.commit()
        db.refresh(conv)
    return conv


@app.get("/api/chat/conversations")
def list_conversations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Customer: list their own conversations (one per event they messaged).
    Admin: list all conversations across all events.
    """
    if current_user.role == "admin":
        convs = db.query(Conversation).order_by(Conversation.last_message_at.desc()).all()
    else:
        convs = db.query(Conversation).filter(
            Conversation.customer_id == current_user.id
        ).order_by(Conversation.last_message_at.desc()).all()

    result = []
    for c in convs:
        last_msg = c.chat_messages[-1] if c.chat_messages else None
        result.append({
            "id": c.id,
            "event_id": c.event_id,
            "event_name": c.event.event_name if c.event else "",
            "customer_id": c.customer_id,
            "customer_name": c.customer.full_name if c.customer else "",
            "unread_for_admin": bool(c.unread_for_admin),
            "unread_for_customer": bool(c.unread_for_customer),
            "last_message": last_msg.content[:60] if last_msg else None,
            "last_message_at": c.last_message_at,
        })
    return result


@app.get("/api/chat/conversations/{conv_id}/messages")
def get_conversation_messages(conv_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Access control
    if current_user.role != "admin" and conv.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    # Mark as read
    if current_user.role == "admin":
        conv.unread_for_admin = 0
    else:
        conv.unread_for_customer = 0
    db.commit()

    messages = conv.chat_messages
    return [
        {
            "id": m.id,
            "sender_id": m.sender_id,
            "sender_name": m.sender.full_name,
            "sender_role": m.sender.role,
            "content": m.content,
            "sent_at": m.sent_at,
        }
        for m in messages
    ]


@app.post("/api/chat/conversations/{conv_id}/messages", status_code=201)
def send_chat_message(conv_id: int, body: MessageCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conv = db.query(Conversation).filter(Conversation.id == conv_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if current_user.role != "admin" and conv.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    if not body.content.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    msg = ChatMessage(
        conversation_id=conv_id,
        sender_id=current_user.id,
        content=body.content.strip(),
        sent_at=datetime.now()
    )
    db.add(msg)

    # Update unread flags
    if current_user.role == "admin":
        conv.unread_for_customer = 1
    else:
        conv.unread_for_admin = 1
    conv.last_message_at = datetime.now()
    db.commit()
    db.refresh(msg)

    return {
        "id": msg.id,
        "sender_id": msg.sender_id,
        "sender_name": current_user.full_name,
        "sender_role": current_user.role,
        "content": msg.content,
        "sent_at": msg.sent_at,
    }


@app.post("/api/chat/events/{event_id}/start", status_code=201)
def start_conversation(event_id: int, body: MessageCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Customer starts (or continues) a conversation about an event and sends the first message."""
    if current_user.role == "admin":
        raise HTTPException(status_code=400, detail="Admins cannot start conversations")
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    if not body.content.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    conv = _get_or_create_conversation(event_id, current_user.id, db)
    msg = ChatMessage(
        conversation_id=conv.id,
        sender_id=current_user.id,
        content=body.content.strip(),
        sent_at=datetime.now()
    )
    db.add(msg)
    conv.unread_for_admin = 1
    conv.last_message_at = datetime.now()
    db.commit()
    db.refresh(msg)
    return {"conversation_id": conv.id, "message_id": msg.id}


@app.get("/api/chat/unread-count")
def chat_unread_count(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == "admin":
        count = db.query(Conversation).filter(Conversation.unread_for_admin == 1).count()
    else:
        count = db.query(Conversation).filter(
            Conversation.customer_id == current_user.id,
            Conversation.unread_for_customer == 1
        ).count()
    return {"unread_count": count}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _format_image_url(image_url):
    if not image_url:
        return None

    if image_url.startswith("http://127.0.0.1:8000"):
        return image_url.replace("http://127.0.0.1:8000", "")

    if image_url.startswith("http://localhost:8000"):
        return image_url.replace("http://localhost:8000", "")

    return image_url
def _format_event(event: Event) -> dict:
    return {
        "id": event.id,
        "event_name": event.event_name,
        "description": event.description,
        "venue": event.venue,
        "address_line": event.address_line,
        "city": event.city,
        "state": event.state,
        "pincode": event.pincode,
        "category": event.category,
        "event_date": event.event_date,
        "ticket_price": float(event.ticket_price),
        "available_seats": event.available_seats,
        "image_url": _format_image_url(event.image_url),        "admin_id": event.admin_id,
    }


def _format_message(m: Message) -> dict:
    return {
        "id": m.id,
        "event_id": m.event_id,
        "event_name": m.event.event_name if m.event else "",
        "sender_name": m.sender.full_name,
        "sender_role": m.sender.role,
        "content": m.content,
        "sent_at": m.sent_at,
        "reply": m.reply,
        "replied_at": m.replied_at,
        "is_read": bool(m.is_read),
    }
