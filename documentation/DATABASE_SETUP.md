# Eventora – Database Setup and Migrations

This document explains how to configure the MySQL database, establish the database connection, understand the database structure, and execute the migration scripts for Eventora.

## 1. Database Technology

Eventora uses:

- MySQL – Relational database management system.
- SQLAlchemy – Python ORM for database operations.
- PyMySQL – MySQL database connector.

Database name:

```text
event_ticket_booking
```

## 2. Prerequisites

Before configuring the database, ensure that you have installed:

- MySQL Server
- MySQL Workbench (optional)
- Python
- Required backend dependencies

Make sure MySQL Server is running before proceeding.

## 3. Create the Database

Open MySQL Workbench or your MySQL command-line client.

Execute:

```sql
CREATE DATABASE event_ticket_booking;
```

To verify that the database was created:

```sql
SHOW DATABASES;
```

Select the database:

```sql
USE event_ticket_booking;
```

## 4. Configure Database Connection

Navigate to the backend directory.

Create or update the `.env` file.

Add the following database configuration:

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=event_ticket_booking
```

Replace the placeholder values with your actual MySQL credentials.

### Database Connection Implementation

The database connection is configured in:

```text
backend/app/database.py
```

The application uses SQLAlchemy to construct the MySQL database connection URL.

The following components are configured:

- `create_engine()` – Establishes the database engine.
- `SessionLocal` – Creates database sessions.
- `Base` – Provides the declarative base for SQLAlchemy models.
- `get_db()` – Provides database sessions to application endpoints and closes them after use.

## 5. Database Models

Eventora uses SQLAlchemy models to represent its database tables.

The models are defined in:

```text
backend/app/models.py
```

The application contains the following main models:

| Model | Table | Description |
|---|---|---|
| User | users | Stores customer and administrator information |
| Event | events | Stores event details and available seats |
| Booking | bookings | Stores ticket booking information and pricing |
| CouponCode | coupon_codes | Stores discount coupon information |
| Message | messages | Stores event-related messages and replies |
| Conversation | conversations | Stores customer-admin conversations |
| ChatMessage | chat_messages | Stores individual chat messages |

### Database Relationships

- A user can have multiple bookings.
- An event can have multiple bookings.
- A user can send multiple messages.
- Events are associated with administrators.
- Conversations connect customers with events.
- Chat messages belong to conversations and identify their senders.

## 6. Database Migration Scripts

Eventora includes three migration scripts to apply database schema changes.

Location:

```text
backend/
│
├── migrate.py
├── migrate2.py
└── migrate3.py
```

These scripts update the existing database structure as new application functionality is introduced.

They check whether columns or tables already exist before adding them, allowing the migrations to be executed again without attempting to recreate existing schema elements.

### Migration 1 – migrate.py

This migration introduces additional event information, booking price breakdown fields, and new tables.

**Changes to the `events` table:**

| Column | Description |
|---|---|
| description | Event description |
| image_url | Event image location |
| admin_id | Administrator associated with the event |

**Changes to the `bookings` table:**

| Column | Description |
|---|---|
| base_price | Base ticket price |
| gst_amount | GST amount |
| platform_fee | Platform fee |
| discount_amount | Applied discount |
| coupon_code | Applied coupon code |

The migration also backfills existing booking records by copying their previous `total_price` into `base_price` when that column is first added.

**New tables:**

- `coupon_codes`
- `messages`

### Migration 2 – migrate2.py

This migration introduces additional event address information, message functionality, and user profile fields.

**Changes to the `events` table:**

| Column | Description |
|---|---|
| address_line | Event address |
| city | Event city |
| state | Event state |
| pincode | Event postal code |

**Changes to the `messages` table:**

| Column | Description |
|---|---|
| is_read | Tracks whether a message has been read |
| reply | Stores the administrator's reply |
| replied_at | Stores the reply timestamp |

**Changes to the `users` table:**

| Column | Description |
|---|---|
| phone | User's phone number |
| bio | User profile description |
| avatar_url | User profile image location |

### Migration 3 – migrate3.py

This migration introduces the customer-admin chat functionality.

**New tables:**

1. `conversations`
   - Stores conversation information.
   - Associates conversations with events and customers.
   - Tracks unread messages for administrators and customers.
   - Stores the last message timestamp.

2. `chat_messages`
   - Stores individual chat messages.
   - Associates messages with conversations and their senders.
   - Stores message content and timestamps.

A unique constraint on `(event_id, customer_id)` prevents multiple conversation records for the same customer and event.

## 7. Executing Database Migrations

### Important: Initial Database Schema

The migration scripts are incremental migrations. They assume that the foundational tables, particularly `users`, `events`, and `bookings`, already exist.

Creating an empty MySQL database alone does not create these foundational tables.

Ensure that the initial tables have been created using the project's initial schema setup before executing the migration scripts.

### Step 1: Navigate to the Backend Directory

```bash
cd backend
```

### Step 2: Activate the Virtual Environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Execute Migration 1

```bash
python migrate.py
```

### Step 4: Execute Migration 2

```bash
python migrate2.py
```

### Step 5: Execute Migration 3

```bash
python migrate3.py
```

### Migration Execution Order

Always execute the scripts in this order:

```text
migrate.py
    |
    v
migrate2.py
    |
    v
migrate3.py
```

Each script prints messages indicating the columns or tables it adds.

A successful execution should display a completion message.

**Note:** The scripts check for existing columns and tables, but they do not provide full transactional rollback or replace a dedicated migration framework. Back up important databases before applying schema changes.

## 8. Verify Database Tables

After executing the migrations, open MySQL Workbench or your MySQL command-line client.

Select the database:

```sql
USE event_ticket_booking;
```

Display the available tables:

```sql
SHOW TABLES;
```

You should find the following tables:

```text
users
events
bookings
coupon_codes
messages
conversations
chat_messages
```

To inspect a particular table:

```sql
DESCRIBE users;
```

For example, to inspect the event table:

```sql
DESCRIBE events;
```

To view booking information:

```sql
DESCRIBE bookings;
```

## 9. Troubleshooting

### Error: Access denied for MySQL user

Possible cause:
- Incorrect MySQL username or password.

Solution:
- Verify `DB_USER` and `DB_PASSWORD` in `.env`.

### Error: Unknown database

Possible cause:
- The database has not been created.
- The database name in `.env` is incorrect.

Solution:

```sql
CREATE DATABASE event_ticket_booking;
```

Verify that `DB_NAME` matches the database name.

### Error: Table does not exist during migration

Possible cause:
- The foundational database tables have not been initialized.

Solution:
- Complete the initial schema setup before running the migration scripts.

### Error: Column already exists

The migration scripts check for existing columns before adding them.

If you encounter this error, inspect the table structure and verify that the migration has not been partially applied or that the database schema has not been changed manually.

## 10. Important Notes

- Start MySQL Server before running the backend.
- Configure database credentials in the backend `.env` file.
- Create the database before initializing its tables.
- Ensure foundational tables exist before running incremental migrations.
- Execute migration scripts in the specified order.
- Back up important database data before applying schema changes.
- Never upload database credentials or `.env` files to GitHub.

---

**Project:** Eventora – Event Ticket Booking System

**Database:** MySQL

**ORM:** SQLAlchemy

**Database Driver:** PyMySQL