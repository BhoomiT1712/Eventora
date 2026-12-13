# Eventora – Event Ticket Booking System

Eventora is a full-stack event ticket booking application that allows users to discover events, book tickets, manage reservations, and communicate with administrators.

The application provides a separate admin interface for managing events, ticket availability, coupons, and customer communications.

## Features

### Customer Features

- User registration and login.
- JWT-based authentication.
- Browse upcoming events.
- Search and filter events by:
  - Event name
  - Category
  - Venue
  - Event date
  - Ticket price
- View detailed event information.
- Book multiple tickets.
- Automatic ticket price calculation, including GST and platform fees.
- Apply discount coupons.
- Preview booking prices before confirming a booking.
- View booking history.
- Filter bookings by upcoming, attended, and cancelled status.
- Cancel eligible bookings.
- View and update profile information.
- Upload profile avatars.
- Communicate with administrators through event messages and chat.
- Receive email notifications for booking confirmation and cancellation.
- Receive email reminders one day before confirmed events.

### Admin Features

- Admin-only authentication and protected routes.
- Create, view, update, and delete events.
- Upload event images.
- Add additional seats to existing events.
- Manage coupon codes.
- Activate and deactivate coupons.
- View customer messages and reply to them.
- Manage conversations with customers.
- Monitor unread message notifications.

### Booking and Pricing

Eventora includes booking and pricing rules to help prevent invalid reservations.

- Prevents booking events that have already started.
- Validates ticket quantities.
- Checks available seat capacity before booking.
- Updates available seats after successful bookings.
- Restores seats when a booking is cancelled.
- Prevents customers from cancelling another customer's booking.
- Prevents cancellation after an event has started.
- Stores booking details, including ticket quantity, price breakdown, booking date, and status.

The price calculation includes:

- Base ticket price
- Coupon discount, when applicable
- 18% GST
- 2% platform fee

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, JavaScript |
| Frontend tooling | Vite |
| Styling | Tailwind CSS 4, CSS |
| Routing | React Router |
| API communication | Axios |
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Database | MySQL |
| Database driver | PyMySQL |
| Authentication | JWT |
| Password security | bcrypt |
| Validation | Pydantic |
| Email notifications | Gmail SMTP |
| Scheduled reminders | APScheduler |
| Testing | Pytest, FastAPI TestClient |

## Project Architecture

Eventora follows a frontend-backend architecture.

```text
                 CUSTOMER / ADMIN
                        |
                        |
                 React Frontend
                        |
                  REST API Requests
                        |
                        |
                  FastAPI Backend
                        |
          +-------------+-------------+
          |             |             |
       Security       Services      Models
          |             |             |
          +-------------+-------------+
                        |
                   SQLAlchemy
                        |
                    MySQL DB
```

### Frontend

The React frontend provides the user interface and communicates with the backend through REST API requests.

It includes:
- React components and pages.
- React Router for navigation.
- AuthContext for authentication state management.
- Protected routes based on user authentication and role.
- API service for backend communication.
- Shared layouts and reusable UI components.

### Backend

The FastAPI backend handles application logic and exposes REST API endpoints.

Its responsibilities include:
- User registration and login.
- JWT authentication and authorization.
- Event management.
- Ticket booking and cancellation.
- Coupon validation.
- Profile management.
- Customer-admin messaging.
- Email notifications.
- Scheduled event reminders.

### Database

MySQL is used for persistent data storage, with SQLAlchemy handling database operations.

The application uses the following main database models:

| Model | Purpose |
|---|---|
| User | Stores customer and administrator information |
| Event | Stores event details and ticket availability |
| Booking | Stores ticket booking and pricing information |
| CouponCode | Stores discount coupon information |
| Message | Stores event-related messages and replies |
| Conversation | Stores customer-admin conversations |
| ChatMessage | Stores individual chat messages |

## Project Structure

```text
Eventora/
│
├── backend/
│   │
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── security.py
│   │
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_events.py
│   │   └── test_main.py
│   │
│   ├── uploads/
│   ├── create_admin.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   │
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   │   └── AuthContext.jsx
│   │   ├── pages/
│   │   ├── services/
│   │   │   ├── api.js
│   │   │   └── authService.js
│   │   ├── styles/
│   │   │   └── eventora-theme.css
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   │
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

## Installation and Setup

Follow these steps to run Eventora locally.

### Prerequisites

Install the following:

- Python
- Node.js and npm
- MySQL Server
- Git

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd Eventora
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

Windows:

```powershell
.venv\Scripts\activate
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

### 3. Database Configuration

Create a MySQL database:

```sql
CREATE DATABASE eventora;
```

Configure your database connection details in the backend `.env` file.

### 4. Environment Variables

Create a `.env` file inside the `backend` directory.

Add the required configuration:

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=eventora

JWT_SECRET=your_secret_key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

MAIL_FROM=your_gmail@gmail.com
MAIL_PASSWORD=your_gmail_app_password
MAIL_FROM_NAME=Eventora
```

Replace the placeholder values with your own configuration.

For Gmail SMTP, use a Google App Password where required rather than your regular Gmail password.

**Important:** Never upload your `.env` file or actual credentials to GitHub.

### 5. Create an Administrator Account

The project includes a script for creating an administrator account.

From the backend directory, run:

```bash
python create_admin.py
```

The script checks whether the configured administrator email already exists before creating an account.

Configure a secure administrator password before running the script. Do not publish default administrator credentials.

### 6. Start the Backend Server

From the backend directory:

```bash
uvicorn app.main:app --reload
```

The backend API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 7. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

## API Overview

The backend exposes REST API endpoints for the application's main functionality.

| Module | Endpoint | Method | Purpose |
|---|---|---|---|
| Authentication | `/api/auth/register` | POST | Register a user |
| Authentication | `/api/auth/login` | POST | Log in |
| Profile | `/api/profile/me` | GET | Get current user's profile |
| Profile | `/api/profile/me` | PUT | Update profile |
| Events | `/api/events` | GET | List upcoming events |
| Events | `/api/events/search` | GET | Search and filter events |
| Events | `/api/events/{event_id}` | GET | Get event details |
| Admin Events | `/api/events` | POST | Create an event |
| Admin Events | `/api/events/{event_id}` | PUT | Update an event |
| Admin Events | `/api/events/{event_id}` | DELETE | Delete an event |
| Bookings | `/api/events/{event_id}/book` | POST | Book tickets |
| Bookings | `/api/bookings/me` | GET | View personal bookings |
| Bookings | `/api/bookings/{booking_id}/cancel` | POST | Cancel a booking |
| Coupons | `/api/coupons` | POST | Create a coupon |
| Messages | `/api/events/{event_id}/messages` | POST | Send an event message |
| Chat | `/api/chat/conversations` | GET | View conversations |

Most protected endpoints require a valid JWT access token in the Authorization header.

```http
Authorization: Bearer <access_token>
```

For the complete endpoint documentation, start the backend and visit `/docs`.

## Email Notifications and Reminders

Eventora uses Gmail SMTP for email notifications.

Emails are sent for:
- Successful ticket bookings.
- Booking cancellations.
- Upcoming confirmed events.

A scheduled background job checks for confirmed bookings associated with events happening the following day and sends reminder emails.

The reminder job is scheduled to run daily at 8:00 AM using APScheduler.

Email functionality requires valid SMTP configuration in the backend environment variables.

## Testing

The backend uses Pytest and FastAPI's TestClient for automated API testing.

The tests cover:

- User registration and authentication.
- Password hashing.
- Duplicate email validation.
- Event creation and management.
- Event searching and filtering.
- Admin authorization.
- Ticket booking and availability validation.
- Booking ownership.
- Booking cancellation.
- Seat restoration.

Run the tests from the backend directory:

```bash
pytest
```

## Future Enhancements

Potential areas for further development include:

- Google OAuth authentication.
- Email OTP verification during registration.
- Mobile number verification.
- SMS notifications.
- Online payment gateway integration.
- Enhanced analytics and reporting.
## Installation and Setup

For detailed instructions on configuring the database, setting up the backend, installing frontend dependencies, and running Eventora locally, refer to the [Setup Guide](./documentation/SETUP.md).
## Author

Developed as a full-stack Event Ticket Booking System project.

**Project Name:** Eventora  
**Category:** Full-Stack Web Application