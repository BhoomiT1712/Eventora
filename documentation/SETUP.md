# Eventora – Installation and Setup Guide

This guide explains how to configure and run Eventora locally.

Eventora consists of two applications:

- **Backend:** FastAPI, Python, and MySQL.
- **Frontend:** React, Vite, and Tailwind CSS.

Both applications must be running simultaneously.

---

# 1. Prerequisites

Before setting up the project, install the following:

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

After activation, the terminal should display `(venv)` or `(.venv)`.

## Step 4: Install Backend Dependencies

```bash
pip install -r requirements.txt
```

Make sure the dependencies used by the application are installed. In particular, the application imports APScheduler and PyJWT, so install them if they are not already included:

```bash
pip install apscheduler PyJWT
```

## Step 5: Configure the MySQL Database

Start your MySQL Server.

Open MySQL Workbench or your MySQL command-line client and execute:

```sql
CREATE DATABASE event_ticket_booking;
```

The database name must match the configuration in your backend environment file.

## Step 6: Configure Environment Variables

Inside the `backend` directory, create a file named `.env`.

Add the following configuration:

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=event_ticket_booking

JWT_SECRET=your_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

MAIL_FROM=your_gmail@gmail.com
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM_NAME=Eventora
```

Replace the placeholder values with your actual configuration.

### Database Configuration

- `DB_USER`: Your MySQL username.
- `DB_PASSWORD`: Your MySQL password.
- `DB_HOST`: MySQL server address.
- `DB_PORT`: MySQL server port.
- `DB_NAME`: Eventora database name.

### JWT Configuration

- `JWT_SECRET`: Secret key used for JWT authentication.
- `JWT_ALGORITHM`: JWT signing algorithm.
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Access token expiration time.

Use a strong, randomly generated JWT secret for your local configuration.

### Email Configuration

- `MAIL_FROM`: Gmail address used to send emails.
- `MAIL_PASSWORD`: Gmail App Password.
- `MAIL_FROM_NAME`: Sender name displayed in emails.

**Important:** Never upload your `.env` file, Gmail App Password, JWT secret, or database password to GitHub.

## Step 7: Initialize Database Tables

The project includes database migration scripts:

```text
migrate.py
migrate2.py
migrate3.py
```

Review these scripts and execute the required migrations in their intended order from the backend directory.

Ensure that the database tables are initialized before starting the application.

## Step 8: Create an Administrator Account

The project includes a script for creating an administrator account.

Run:

```bash
python create_admin.py
```

The script checks whether the administrator account already exists before creating it.

**Security note:** Configure a secure administrator password before running this script. Do not publish hardcoded administrator credentials in your GitHub repository.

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

If Axios is not installed as a project dependency, install it using:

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

To run Eventora, both the backend and frontend servers must remain active.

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

**Security:** Never share your Gmail App Password with interviewers or upload it to GitHub.

## Email Reminder Functionality

Eventora uses APScheduler to run a background reminder job.

The scheduler is configured to run daily at **8:00 AM**.

It checks for confirmed bookings associated with events happening the following day and sends reminder emails to the customers.

### How to Test Email Reminders

For demonstration purposes, you can:

1. Configure Gmail SMTP using your own test Gmail account.
2. Register a customer account using an email address you can access.
3. Create an event scheduled for the following day.
4. Book tickets for that event.
5. Verify that the booking is confirmed.
6. Wait for the scheduled reminder job to execute.
7. Check the customer's email inbox.

### Testing Without Waiting Until 8:00 AM

For development and interview demonstrations, you can temporarily change the scheduler interval to run more frequently.

For example, you can configure it to run every minute during testing.

After testing, restore the original daily 8:00 AM schedule.

Restart the backend whenever you change the scheduler configuration.

**Note:** The reminder functionality requires the backend application to be running when the scheduled job is due.

---

# 6. Running Backend Tests

Eventora uses Pytest and FastAPI TestClient for backend testing.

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

---

# 7. Useful Commands

| Task | Command |
|---|---|
| Create virtual environment | `python -m venv .venv` |
| Activate environment (Windows) | `.venv\Scripts\Activate.ps1` |
| Install backend dependencies | `pip install -r requirements.txt` |
| Start backend | `uvicorn app.main:app --reload` |
| Run backend tests | `pytest` |
| Install frontend dependencies | `npm install` |
| Start frontend | `npm run dev` |
| Build frontend | `npm run build` |
| Run frontend linting | `npm run lint` |

---

# 8. Important Notes

- MySQL Server must be running before starting the backend.
- The backend and frontend must both be running to use the application.
- Configure the `.env` file before starting the backend.
- Gmail SMTP credentials are required for email notifications.
- The administrator account must be created before accessing admin-only functionality.
- Never commit `.env`, `.venv`, `node_modules`, or sensitive credentials to GitHub.

---

**Project:** Eventora – Event Ticket Booking System  
**Backend:** FastAPI  
**Frontend:** React + Vite  
**Database:** MySQL