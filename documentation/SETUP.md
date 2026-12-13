# Eventora – Installation and Setup Guide

This guide explains how to configure and run Eventora locally.

Eventora consists of two applications:

- **Backend:** FastAPI, Python, and MySQL.
- **Frontend:** React, Vite, and Tailwind CSS.

Both applications must be running simultaneously to use the application.

---

# 1. Prerequisites

Before setting up the project, install the following software:

| Software | Purpose |
|---|---|
| Python | Backend development |
| Node.js and npm | Frontend development |
| MySQL Server | Database |
| MySQL Workbench | Database management (optional) |
| Git | Version control |

---

# 2. Backend Setup

## Step 1: Navigate to the Backend Directory

Open a terminal in the project root directory.

```bash
cd backend
```

## Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

## Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

For Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

For macOS/Linux:

```bash
source .venv/bin/activate
```

After activation, the terminal should display `(.venv)`.

## Step 4: Install Backend Dependencies

```bash
pip install -r requirements.txt
```

The application also uses APScheduler and PyJWT. If they are not included in the installed dependencies, install them using:

```bash
pip install APScheduler PyJWT
```

## Step 5: Configure Environment Variables

A `.env.example` file is provided inside the backend directory.

Create your own `.env` file by copying the example.

For Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

For macOS/Linux:

```bash
cp .env.example .env
```

Open `.env` and configure the following variables:

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=event_ticket_booking

TEST_DB_NAME=event_ticket_booking_test

JWT_SECRET=your_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

MAIL_FROM=your_gmail@gmail.com
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM_NAME=Eventora
```

Replace the placeholder values with your own configuration.

### Environment Variable Description

**Database Configuration**

- `DB_USER`: MySQL username.
- `DB_PASSWORD`: MySQL password.
- `DB_HOST`: MySQL server address.
- `DB_PORT`: MySQL server port.
- `DB_NAME`: Main Eventora database name.
- `TEST_DB_NAME`: Database used for backend testing.

**JWT Configuration**

- `JWT_SECRET`: Secret key used for JWT authentication.
- `JWT_ALGORITHM`: JWT signing algorithm.
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration time.

**Email Configuration**

- `MAIL_FROM`: Gmail address used to send emails.
- `MAIL_PASSWORD`: Gmail App Password.
- `MAIL_FROM_NAME`: Sender name displayed in emails.

Never share your actual `.env` file, database password, JWT secret, or Gmail App Password.

## Step 6: Configure the MySQL Database

Start your MySQL Server.

Open MySQL Workbench or your MySQL command-line client and execute:

```sql
CREATE DATABASE event_ticket_booking;
CREATE DATABASE event_ticket_booking_test;
```

The first database stores the application's actual data.

The second database is used exclusively for backend testing.

## Step 7: Initialize Database Tables

Eventora includes a database initialization script named `create_tables.py`.

After creating the main database and configuring `.env`, run:

```bash
python create_tables.py
```

This script:

- Connects to the main MySQL database.
- Registers the SQLAlchemy models.
- Creates the seven required database tables if they do not already exist.
- Preserves existing tables and records.

The application uses the following tables:

- users
- events
- bookings
- coupon_codes
- messages
- conversations
- chat_messages

### Database Migrations

The project also includes three migration scripts:

```text
migrate.py
migrate2.py
migrate3.py
```

These scripts handle additional database schema changes.

Execute them in the following order:

```bash
python migrate.py
python migrate2.py
python migrate3.py
```

Run these migrations after initializing the database tables.

## Step 8: Create an Administrator Account

Eventora includes a script for creating an administrator account.

Run:

```bash
python create_admin.py
```

The script checks whether the administrator account already exists before creating it.

**Security note:** The current script contains hardcoded demonstration credentials. Review and replace these credentials before distributing the project. Never reuse demonstration credentials in a real deployment.

## Step 9: Start the Backend Server

Run:

```bash
uvicorn app.main:app --reload
```

The backend server will start at:

```text
http://127.0.0.1:8000
```

### Access API Documentation

FastAPI automatically provides interactive API documentation.

Open:

```text
http://127.0.0.1:8000/docs
```

You can explore and test the available API endpoints from this page.

---

# 3. Frontend Setup

Keep the backend server running.

Open a second terminal.

## Step 1: Navigate to the Frontend Directory

From the project root:

```bash
cd frontend
```

## Step 2: Install Frontend Dependencies

```bash
npm install
```

If Axios is not included in the project's dependencies, install it using:

```bash
npm install axios
```

## Step 3: Start the Frontend Development Server

```bash
npm run dev
```

Vite will start the frontend development server.

Open:

```text
http://localhost:5173
```

Eventora should now be accessible through your browser.

---

# 4. Running Both Applications

Both the backend and frontend servers must remain active while using Eventora.

Open two separate terminals.

### Terminal 1 – Backend

```bash
cd backend
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

### Terminal 2 – Frontend

```bash
cd frontend
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173`

---

# 5. Email Notification Configuration

Eventora uses Gmail SMTP to send email notifications.

The application supports:

- Booking confirmation emails.
- Booking cancellation emails.
- Upcoming event reminder emails.

## Gmail SMTP Configuration

To enable email functionality:

1. Sign in to the Gmail account you want to use for sending application emails.
2. Enable two-step verification on your Google account.
3. Generate a Google App Password if your account is eligible.
4. Add the generated App Password to the `MAIL_PASSWORD` variable in your backend `.env` file.
5. Restart the backend server.

Never share your Gmail App Password or upload it to GitHub.

## Email Reminder Functionality

Eventora uses APScheduler to run a background reminder job.

The scheduler is configured to run daily at **8:00 AM**.

It checks for confirmed bookings associated with events happening the following day and sends reminder emails to customers.

### How to Test Email Reminders

For demonstration purposes:

1. Configure Gmail SMTP using your own test Gmail account.
2. Register a customer account using an email address you can access.
3. Create an event scheduled for the following day.
4. Book tickets for that event.
5. Verify that the booking is confirmed.
6. Wait for the scheduled reminder job to execute.
7. Check the customer's email inbox.

### Testing Without Waiting Until 8:00 AM

For development and interview demonstrations, you can temporarily change the scheduler interval to run more frequently.

For example, configure it to run every minute during testing.

After testing, restore the original daily 8:00 AM schedule.

Restart the backend whenever you change the scheduler configuration.

**Note:** The backend application must remain running when the scheduled reminder job is due.

---

# 6. Running Backend Tests

Eventora uses Pytest and FastAPI TestClient for backend testing.

The tests use a separate MySQL test database named `event_ticket_booking_test`.

Make sure this database exists and that `TEST_DB_NAME` is correctly configured in `.env`.

Navigate to the backend directory and activate the virtual environment.

Run:

```bash
pytest
```

The tests cover:

- User registration and login.
- Password hashing.
- Duplicate email validation.
- Event creation and management.
- Event searching and filtering.
- Admin authorization.
- Ticket booking.
- Ticket availability validation.
- Booking ownership.
- Booking cancellation.
- Seat restoration.
- Database configuration and model validation.

**Important:** The test database is separate from the main application database. The test fixture creates and drops its tables during testing. Do not configure the test database to point to your main database.

---

# 7. Useful Commands

| Task | Command |
|---|---|
| Create virtual environment | `python -m venv .venv` |
| Activate environment (Windows) | `.venv\Scripts\Activate.ps1` |
| Install backend dependencies | `pip install -r requirements.txt` |
| Create database tables | `python create_tables.py` |
| Run first migration | `python migrate.py` |
| Run second migration | `python migrate2.py` |
| Run third migration | `python migrate3.py` |
| Create administrator | `python create_admin.py` |
| Start backend | `uvicorn app.main:app --reload` |
| Run backend tests | `pytest` |
| Install frontend dependencies | `npm install` |
| Start frontend | `npm run dev` |
| Build frontend | `npm run build` |
| Run frontend linting | `npm run lint` |

---

# 8. Important Notes

- MySQL Server must be running before starting the backend.
- Create both the main and test databases before running the project and its tests.
- Configure the `.env` file before starting the backend.
- Initialize the main database tables before running the migration scripts.
- Execute migration scripts in the specified order.
- The administrator account must be created before accessing admin-only functionality.
- Gmail SMTP credentials are required for email notifications.
- Both backend and frontend servers must be running to use the application.
- Never distribute `.env`, `.venv`, `node_modules`, or sensitive credentials.

---

**Project:** Eventora – Event Ticket Booking System  
**Backend:** FastAPI  
**Frontend:** React + Vite  
**Database:** MySQL