from app.database import SessionLocal
from app.models import User
from app.security import hash_password

db = SessionLocal()

try:
    admin_email = "admin@eventbooking.demo"

    existing_admin = db.query(User).filter(
        User.email == admin_email
    ).first()

    if existing_admin:
        print("Admin account already exists.")

    else:
        admin = User(
            full_name="System Admin",
            email=admin_email,
            hashed_password=hash_password("Admin@12345"),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully.")

finally:
    db.close()