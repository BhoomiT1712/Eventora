# Eventora – API Reference

This document provides an overview of the REST API endpoints used in Eventora, including HTTP methods, request parameters, authentication requirements, and example request bodies.

## 1. API Overview

| Property | Value |
|---|---|
| Application | Eventora |
| Backend Framework | FastAPI |
| API Architecture | REST |
| Authentication | JWT Bearer Token |
| Database | MySQL |
| Base URL | `http://127.0.0.1:8000` |

### Interactive API Documentation

Eventora uses FastAPI, which automatically generates interactive API documentation.

After starting the backend, access:

`http://127.0.0.1:8000/docs`

You can explore endpoints, provide request data, authorize using JWT tokens, and execute API requests directly from the browser.

---

# 2. Authentication Endpoints

Authentication endpoints allow customers to register and log in.

### 2.1 Register User

| Property | Details |
|---|---|
| Endpoint | `/api/auth/register` |
| Method | POST |
| Authentication | Not required |
| Purpose | Register a new customer |

**Request Body:**

```json
{
  "full_name": "John Doe",
  "email": "john@example.com",
  "password": "Password@123"
}
```

**Fields:**

| Field | Type | Required |
|---|---|---|
| full_name | String | Yes |
| email | String | Yes |
| password | String | Yes |

Newly registered users receive the customer role.

### 2.2 Login User

| Property | Details |
|---|---|
| Endpoint | `/api/auth/login` |
| Method | POST |
| Authentication | Not required |
| Purpose | Authenticate a user and generate a JWT access token |

**Request Body:**

```json
{
  "email": "john@example.com",
  "password": "Password@123"
}
```

**Successful Response:**

The response includes:

- `access_token`
- `token_type`
- `role`
- `full_name`
- `user_id`

The access token is used to access protected endpoints.

---

# 3. User Profile Endpoints

### 3.1 Get Current User Profile

| Property | Details |
|---|---|
| Endpoint | `/api/profile/me` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve the authenticated user's profile |

### 3.2 Update User Profile

| Property | Details |
|---|---|
| Endpoint | `/api/profile/me` |
| Method | PUT |
| Authentication | Required |
| Purpose | Update profile information |

**Request Body:**

```json
{
  "full_name": "John Doe",
  "phone": "9876543210"
}
```

### 3.3 Upload Profile Avatar

| Property | Details |
|---|---|
| Endpoint | `/api/profile/avatar` |
| Method | POST |
| Authentication | Required |
| Content Type | Multipart form data |
| Purpose | Upload a profile image |

The request contains an uploaded image file.

---

# 4. Event Endpoints

## 4.1 Get Upcoming Events

| Property | Details |
|---|---|
| Endpoint | `/api/events` |
| Method | GET |
| Authentication | Not required |
| Purpose | Retrieve upcoming events |

## 4.2 Search and Filter Events

| Property | Details |
|---|---|
| Endpoint | `/api/events/search` |
| Method | GET |
| Authentication | Not required |
| Purpose | Search events using available filters |

**Supported Query Parameters:**

| Parameter | Purpose |
|---|---|
| event_name | Search by event name |
| category | Filter by event category |
| venue | Filter by venue |
| start_date | Filter by starting date |
| end_date | Filter by ending date |
| min_price | Minimum ticket price |
| max_price | Maximum ticket price |

Example:

```http
GET /api/events/search?category=Music&min_price=100&max_price=1000
```

## 4.3 Get Event Details

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}` |
| Method | GET |
| Authentication | Not required |
| Purpose | Retrieve details of a specific event |

Example:

```http
GET /api/events/1
```

---

# 5. Admin Event Management Endpoints

The following endpoints require administrator authorization.

## 5.1 Get All Admin Events

| Property | Details |
|---|---|
| Endpoint | `/api/admin/events` |
| Method | GET |
| Authentication | Admin |
| Purpose | Retrieve events through the admin interface |

## 5.2 Create Event

| Property | Details |
|---|---|
| Endpoint | `/api/events` |
| Method | POST |
| Authentication | Admin |
| Purpose | Create a new event |

**Request Body:**

```json
{
  "event_name": "Music Festival",
  "description": "An evening of live music.",
  "venue": "City Convention Centre",
  "address_line": "Main Road",
  "city": "Mumbai",
  "state": "Maharashtra",
  "pincode": "400001",
  "category": "Music",
  "event_date": "2027-05-15T18:00:00",
  "ticket_price": 1500.00,
  "available_seats": 200,
  "image_url": null
}
```

**Validation Rules:**

- Event date cannot be in the past.
- Ticket price must be greater than zero.
- Available seats must be at least one.

## 5.3 Update Event

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}` |
| Method | PUT |
| Authentication | Admin |
| Purpose | Update an existing event |

The request uses the same fields as the event creation request.

## 5.4 Delete Event

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}` |
| Method | DELETE |
| Authentication | Admin |
| Purpose | Delete an event |

Events with existing bookings cannot be deleted.

## 5.5 Upload Event Image

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}/upload-image` |
| Method | POST |
| Authentication | Admin |
| Content Type | Multipart form data |
| Purpose | Upload an event image |

## 5.6 Add Additional Seats

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}/add-seats` |
| Method | POST |
| Authentication | Admin |
| Purpose | Increase available seats for an event |

The request contains the additional seat quantity.

---

# 6. Booking Endpoints

## 6.1 Book Tickets

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}/book` |
| Method | POST |
| Authentication | Required |
| Purpose | Book tickets for an event |

**Request Body:**

```json
{
  "tickets": 2,
  "coupon_code": "SAVE10"
}
```

**Fields:**

| Field | Type | Required |
|---|---|---|
| tickets | Integer | Yes |
| coupon_code | String | No |

**Validation Rules:**

- Ticket quantity must be at least one.
- Requested quantity cannot exceed available seats.
- Past events cannot be booked.

The backend calculates:

- Base ticket price.
- Coupon discount, if applicable.
- 18% GST.
- 2% platform fee.
- Final booking amount.

A successful booking updates the available seat count and sends a booking confirmation email.

## 6.2 Preview Booking Price

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}/price-preview` |
| Method | POST |
| Authentication | Required |
| Purpose | Calculate the booking price before confirmation |

**Request Body:**

```json
{
  "tickets": 2,
  "coupon_code": "SAVE10"
}
```

## 6.3 Get My Bookings

| Property | Details |
|---|---|
| Endpoint | `/api/bookings/me` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve bookings belonging to the authenticated user |

Supported booking filters:

- `all`
- `upcoming`
- `attended`
- `cancelled`

## 6.4 Cancel Booking

| Property | Details |
|---|---|
| Endpoint | `/api/bookings/{booking_id}/cancel` |
| Method | POST |
| Authentication | Required |
| Purpose | Cancel an existing booking |

Cancellation rules:

- Users can only cancel their own bookings.
- Bookings cannot be cancelled after the event starts.
- Seats are restored after successful cancellation.
- A cancellation email is sent.

---

# 7. Coupon Management Endpoints

Coupon management is restricted to administrators.

## 7.1 Create Coupon

| Property | Details |
|---|---|
| Endpoint | `/api/coupons` |
| Method | POST |
| Authentication | Admin |
| Purpose | Create a discount coupon |

**Request Body:**

```json
{
  "code": "SAVE10",
  "discount_percent": 10
}
```

Validation:

- Discount must be greater than zero.
- Discount cannot exceed 100%.

## 7.2 Get Coupons

| Property | Details |
|---|---|
| Endpoint | `/api/coupons` |
| Method | GET |
| Authentication | Admin |
| Purpose | Retrieve coupon information |

## 7.3 Activate or Deactivate Coupon

| Property | Details |
|---|---|
| Endpoint | `/api/coupons/{coupon_id}/toggle` |
| Method | PATCH |
| Authentication | Admin |
| Purpose | Toggle coupon activation status |

## 7.4 Delete Coupon

| Property | Details |
|---|---|
| Endpoint | `/api/coupons/{coupon_id}` |
| Method | DELETE |
| Authentication | Admin |
| Purpose | Delete a coupon |

---

# 8. Customer-Admin Messaging Endpoints

These endpoints support event-related communication between customers and administrators.

## 8.1 Send Event Message

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}/messages` |
| Method | POST |
| Authentication | Required |
| Purpose | Send a message related to an event |

**Request Body:**

```json
{
  "content": "I would like more information about this event."
}
```

## 8.2 Retrieve Event Messages

| Property | Details |
|---|---|
| Endpoint | `/api/events/{event_id}/messages` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve event messages |

Administrators can retrieve all messages for an event, while customers can retrieve their own messages.

## 8.3 Reply to Message

| Property | Details |
|---|---|
| Endpoint | `/api/messages/{message_id}/reply` |
| Method | POST |
| Authentication | Admin |
| Purpose | Reply to a customer's message |

**Request Body:**

```json
{
  "reply": "Thank you for contacting us. We will assist you."
}
```

## 8.4 Mark Message as Read

| Property | Details |
|---|---|
| Endpoint | `/api/messages/{message_id}/read` |
| Method | PATCH |
| Authentication | Required |
| Purpose | Update message read status |

## 8.5 Get Unread Message Count

| Property | Details |
|---|---|
| Endpoint | `/api/messages/unread-count` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve the unread message count |

## 8.6 Get My Messages

| Property | Details |
|---|---|
| Endpoint | `/api/messages/me` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve messages belonging to the authenticated user |

Supports an unread filter.

---

# 9. Chat and Conversation Endpoints

Eventora also provides a conversation-based chat system.

## 9.1 Get Conversations

| Property | Details |
|---|---|
| Endpoint | `/api/chat/conversations` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve conversations |

Administrators can retrieve all conversations, while customers can retrieve their own conversations.

## 9.2 Get Conversation Messages

| Property | Details |
|---|---|
| Endpoint | `/api/chat/conversations/{conv_id}/messages` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve messages belonging to a conversation |

Only the conversation owner or an administrator can access the conversation.

## 9.3 Send Chat Message

| Property | Details |
|---|---|
| Endpoint | `/api/chat/conversations/{conv_id}/messages` |
| Method | POST |
| Authentication | Required |
| Purpose | Send a message in an existing conversation |

The request contains the message content.

## 9.4 Start Event Conversation

| Property | Details |
|---|---|
| Endpoint | `/api/chat/events/{event_id}/start` |
| Method | POST |
| Authentication | Required |
| Purpose | Start or continue a conversation associated with an event |

The customer provides the initial message.

## 9.5 Get Chat Unread Count

| Property | Details |
|---|---|
| Endpoint | `/api/chat/unread-count` |
| Method | GET |
| Authentication | Required |
| Purpose | Retrieve the unread chat message count |

---

# 10. Authentication Headers

Protected endpoints require a valid JWT access token.

After successful login, copy the returned `access_token`.

Include it in the Authorization header:

```http
Authorization: Bearer <access_token>
```

Example:

```http
GET /api/bookings/me
Authorization: Bearer eyJhbGciOi...
```

### Authorization Rules

| User Role | Permissions |
|---|---|
| Customer | Browse events, book tickets, manage personal bookings, communicate with administrators |
| Admin | Manage events, coupons, and customer communications |

Unauthorized requests are rejected by the backend.

---

# 11. Common HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created, where returned |
| 400 | Invalid request or business rule violation |
| 401 | Authentication required or invalid credentials |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 422 | Request validation failed |
| 500 | Internal server error |

Actual status codes depend on the individual endpoint implementation.

---

# 12. Testing API Endpoints

You can test Eventora's endpoints using:

- FastAPI Swagger UI.
- Postman.
- Other REST API clients.

### Using Swagger UI

1. Start the FastAPI backend.
2. Open `http://127.0.0.1:8000/docs`.
3. Select an endpoint.
4. Click **Try it out**.
5. Enter the required request parameters or JSON body.
6. Click **Execute**.
7. Inspect the response.

For protected endpoints, use the Authorize option and provide your JWT access token.

---

**Project:** Eventora – Event Ticket Booking System  
**API Framework:** FastAPI  
**Authentication:** JWT Bearer Authentication  
**API Architecture:** REST