from app.database import engine, Base
from app import models

def create_tables():
    try:
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully!")
    except Exception as e:
        print("Error creating database tables:", e)

if __name__ == "__main__":
    create_tables()