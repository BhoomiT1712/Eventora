from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
import pytest
from datetime import datetime, timedelta
from app.models import Event,User,Booking
from app.security import create_access_token, hash_password

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db]=override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()

def test_get_events(client):
    response=client.get("/api/events")
    assert response.status_code==200
    assert response.json()==[]

def test_get_events_when_events_exist(client,db_session):
    event=Event(
        event_code="EVT001",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now()+timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )
    db_session.add(event)
    db_session.commit()
    response=client.get("/api/events")
    assert response.status_code==200
    assert len(response.json())==db_session.query(Event).count()
    assert response.json()[0]["event_name"]=="Python Workshop"
    assert response.json()[0]["available_seats"]==100

def test_create_event(client, db_session,admin_token):
    event_data = {
        "event_code": "EVT002",
        "event_name": "Java Workshop",
        "venue": "Mumbai",
        "category": "Technology",
        "event_date": "2027-01-15T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }

    response = client.post("/api/events", json=event_data,headers={"Authorization":f"Bearer {admin_token}"})

    assert response.status_code == 201

    created_event = db_session.query(Event).filter(
        Event.event_code == "EVT002"
    ).first()

    assert created_event is not None
    assert created_event.event_name == "Java Workshop"
    assert created_event.available_seats == 100

def test_search_events_by_name(client, db_session):
    event1 = Event(
        event_code="EVT101",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    event2 = Event(
        event_code="EVT102",
        event_name="Music Concert",
        venue="Pune",
        category="Entertainment",
        event_date=datetime.now() + timedelta(days=15),
        ticket_price=1000,
        available_seats=200
    )

    db_session.add_all([event1, event2])
    db_session.commit()

    response = client.get("/api/events/search?event_name=Python")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_name"] == "Python Workshop"
def test_search_events_by_category(client, db_session):
    event1 = Event(
        event_code="EVT201",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    event2 = Event(
        event_code="EVT202",
        event_name="Music Concert",
        venue="Pune",
        category="Entertainment",
        event_date=datetime.now() + timedelta(days=15),
        ticket_price=1000,
        available_seats=200
    )

    db_session.add_all([event1, event2])
    db_session.commit()

    response = client.get("/api/events/search?category=Technology")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "Technology"
def test_search_events_by_name_and_category(client, db_session):
    event1 = Event(
        event_code="EVT301",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    event2 = Event(
        event_code="EVT302",
        event_name="Python Exhibition",
        venue="Pune",
        category="Entertainment",
        event_date=datetime.now() + timedelta(days=15),
        ticket_price=1000,
        available_seats=200
    )

    db_session.add_all([event1, event2])
    db_session.commit()

    response = client.get(
        "/api/events/search?event_name=Python&category=Technology"
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_name"] == "Python Workshop"
    assert response.json()[0]["category"] == "Technology"
def test_update_event(client, db_session,admin_token):
    event = Event(
        event_code="EVT401",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    updated_data = {
        "event_code":"EVT402",
        "event_name": "Advanced Python Workshop",
        "venue": "Pune",
        "category": "Programming",
        "event_date": "2027-02-15T10:00:00",
        "ticket_price": 750,
        "available_seats": 150
    }

    response = client.put(
        f"/api/events/{event.id}",
        json=updated_data,
        headers={"Authorization": f"Bearer {admin_token}"}
    )
   

    assert response.status_code == 200

    db_session.refresh(event)

    assert event.event_name == "Advanced Python Workshop"
    assert event.venue == "Pune"
    assert event.category == "Programming"
    assert event.ticket_price == 750
    assert event.available_seats == 150
def test_update_nonexistent_event(client,admin_token):
    updated_data = {
        "event_code":"EVT9999",
        "event_name": "Advanced Python Workshop",
        "venue": "Pune",
        "category": "Programming",
        "event_date": "2027-02-15T10:00:00",
        "ticket_price": 750,
        "available_seats": 150
    }

    response = client.put(
        "/api/events/9999",
        json=updated_data,
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
def test_delete_event(client, db_session,admin_token):
    event = Event(
        event_code="EVT501",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.delete(f"/api/events/{event.id}",headers={"Authorization":f"Bearer {admin_token}"})

    assert response.status_code == 200

    deleted_event = db_session.query(Event).filter(
        Event.id == event.id
    ).first()

    assert deleted_event is None
def test_cannot_delete_event_with_existing_bookings(
    client, db_session, admin_token, customer_token
):
    event = Event(
        event_code="EVT502",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=98
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    customer = db_session.query(User).filter(
        User.email == "customer@test.com"
    ).first()

    booking = Booking(
        user_id=customer.id,
        event_id=event.id,
        tickets=2,
        total_price=1000,
        booking_date=datetime.now(),
        status="confirmed"
    )

    db_session.add(booking)
    db_session.commit()

    response = client.delete(
        f"/api/events/{event.id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 400

    existing_event = db_session.query(Event).filter(
        Event.id == event.id
    ).first()

    existing_booking = db_session.query(Booking).filter(
        Booking.event_id == event.id
    ).first()

    assert existing_event is not None
    assert existing_booking is not None
def test_delete_nonexistent_event(client,admin_token):
    response = client.delete("/api/events/9999", headers={"Authorization": f"Bearer {admin_token}"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
def test_unauthenticated_user_cannot_create_event(client):
    event_data = {
        "event_code": "EVT601",
        "event_name": "Java Workshop",
        "venue": "Mumbai",
        "category": "Technology",
        "event_date": "2027-03-15T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }

    response = client.post("/api/events", json=event_data)

    assert response.status_code == 401
@pytest.fixture
def admin_token(db_session):
    admin = User(
        full_name="Admin User",
        email="admin@test.com",
        hashed_password=hash_password("admin123"),
        role="admin"
    )

    db_session.add(admin)
    db_session.commit()

    token = create_access_token(
        data={"sub": admin.email}
    )

    return token
@pytest.fixture
def customer_token(db_session):
    customer = User(
        full_name="Test Customer",
        email="customer@test.com",
        hashed_password=hash_password("customer123"),
        role="customer"
    )

    db_session.add(customer)
    db_session.commit()

    token = create_access_token(
        data={"sub": customer.email}
    )

    return token
def test_customer_cannot_create_event(client, customer_token):
    event_data = {
        "event_code": "EVT701",
        "event_name": "Java Workshop",
        "venue": "Mumbai",
        "category": "Technology",
        "event_date": "2027-03-15T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }

    response = client.post(
        "/api/events",
        json=event_data,
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"
    def test_customer_cannot_update_event(client, db_session, customer_token):
        event = Event(
            event_code="EVT702",
            event_name="Python Workshop",
            venue="Mumbai",
            category="Technology",
            event_date=datetime.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
    )

        db_session.add(event)
        db_session.commit()
        db_session.refresh(event)

        updated_data = {
            "event_name": "Advanced Python Workshop",
            "venue": "Pune",
            "category": "Programming",
            "event_date": "2027-02-15T10:00:00",
            "ticket_price": 750,
            "available_seats": 150
        }

        response = client.put(
            f"/api/events/{event.id}",
            json=updated_data,
            headers={"Authorization": f"Bearer {customer_token}"}
        )

        assert response.status_code == 403
        assert response.json()["detail"] == "Admin access required"
def test_customer_cannot_delete_event(client, db_session, customer_token):
    event = Event(
        event_code="EVT801",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.delete(
        f"/api/events/{event.id}",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"

    existing_event = db_session.query(Event).filter(
        Event.id == event.id
    ).first()

    assert existing_event is not None
def test_create_event_with_duplicate_event_code(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    event_data = {
        "event_code": "EVT001",
        "event_name": "Music Concert",
        "venue": "Mumbai",
        "category": "Music",
        "event_date": (datetime.now() + timedelta(days=10)).isoformat(),
        "ticket_price": 500,
        "available_seats": 100
    }

    first_response = client.post(
        "/api/events",
        json=event_data,
        headers=headers
    )

    second_response = client.post(
        "/api/events",
        json=event_data,
        headers=headers
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Event code already exists"
def test_update_event_with_duplicate_event_code(client, db_session, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    first_event = Event(
        event_code="EVT001",
        event_name="Music Concert",
        venue="Mumbai",
        category="Music",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    second_event = Event(
        event_code="EVT002",
        event_name="Tech Conference",
        venue="Pune",
        category="Technology",
        event_date=datetime.now() + timedelta(days=15),
        ticket_price=800,
        available_seats=200
    )

    db_session.add_all([first_event, second_event])
    db_session.commit()

    update_data = {
        "event_code": "EVT001",
        "event_name": "Updated Tech Conference",
        "venue": "Pune",
        "category": "Technology",
        "event_date": (datetime.now() + timedelta(days=20)).isoformat(),
        "ticket_price": 900,
        "available_seats": 150
    }

    response = client.put(
        f"/api/events/{second_event.id}",
        json=update_data,
        headers=headers
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Event code already exists"
def test_get_events_returns_only_upcoming_events(client, db_session):
    upcoming_event = Event(
        event_code="EVT901",
        event_name="Upcoming Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    past_event = Event(
        event_code="EVT902",
        event_name="Past Workshop",
        venue="Pune",
        category="Technology",
        event_date=datetime.now() - timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add_all([upcoming_event, past_event])
    db_session.commit()

    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_name"] == "Upcoming Workshop"
def test_search_events_by_venue(client, db_session):
    event1 = Event(
        event_code="EVT501",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    event2 = Event(
        event_code="EVT502",
        event_name="Java Workshop",
        venue="Pune",
        category="Technology",
        event_date=datetime.now() + timedelta(days=15),
        ticket_price=600,
        available_seats=80
    )

    db_session.add_all([event1, event2])
    db_session.commit()

    response = client.get("/api/events/search?venue=Mumbai")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["venue"] == "Mumbai"
def test_search_events_by_date_range(client, db_session):
    event1 = Event(
        event_code="EVT601",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime(2027, 1, 15, 10, 0),
        ticket_price=500,
        available_seats=100
    )

    event2 = Event(
        event_code="EVT602",
        event_name="Java Workshop",
        venue="Pune",
        category="Technology",
        event_date=datetime(2027, 3, 15, 10, 0),
        ticket_price=600,
        available_seats=80
    )

    db_session.add_all([event1, event2])
    db_session.commit()

    response = client.get(
        "/api/events/search",
        params={
            "start_date": "2027-01-01T00:00:00",
            "end_date": "2027-01-31T23:59:59"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_name"] == "Python Workshop"
def test_search_events_by_price_range(client, db_session):
    event1 = Event(
        event_code="EVT701",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    event2 = Event(
        event_code="EVT702",
        event_name="Java Workshop",
        venue="Pune",
        category="Technology",
        event_date=datetime.now() + timedelta(days=15),
        ticket_price=1500,
        available_seats=80
    )

    db_session.add_all([event1, event2])
    db_session.commit()

    response = client.get(
        "/api/events/search",
        params={
            "min_price": 400,
            "max_price": 800
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_name"] == "Python Workshop"
def test_user_can_book_event(client, db_session, customer_token):
    event = Event(
        event_code="EVT801",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 201
    assert response.json()["message"] == "Booking successful"

    db_session.refresh(event)
    assert event.available_seats == 98
def test_user_cannot_book_zero_tickets(client, db_session, customer_token):
    event = Event(
        event_code="EVT802",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 0},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Tickets must be a whole number greater than zero"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_user_cannot_book_negative_tickets(client, db_session, customer_token):
    event = Event(
        event_code="EVT803",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": -2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Tickets must be a whole number greater than zero"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_user_cannot_book_more_than_available_seats(client, db_session, customer_token):
    event = Event(
        event_code="EVT804",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=5
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 6},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Not enough available seats"

    db_session.refresh(event)
    assert event.available_seats == 5
def test_user_cannot_book_past_event(client, db_session, customer_token):
    event = Event(
        event_code="EVT805",
        event_name="Past Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() - timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot book past events"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_booking_record_is_saved_correctly(client, db_session, customer_token):
    event = Event(
        event_code="EVT806",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 201

    booking = db_session.query(Booking).filter(
        Booking.event_id == event.id
    ).first()

    assert booking is not None
    assert booking.user_id is not None
    assert booking.event_id == event.id
    assert booking.tickets == 2
    assert float(booking.total_price) == 1000.0
    assert booking.status == "confirmed"
def test_admin_can_add_seats(client, db_session, admin_token):
    event = Event(
        event_code="EVT901",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": 50},
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 200

    db_session.refresh(event)
    assert event.available_seats == 150
def test_customer_cannot_add_seats(client, db_session, customer_token):
    event = Event(
        event_code="EVT902",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": 50},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Admin access required"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_admin_cannot_add_zero_seats(client, db_session, admin_token):
    event = Event(
        event_code="EVT903",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": 0},
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Seats must be a whole number greater than zero"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_admin_cannot_add_negative_seats(client, db_session, admin_token):
    event = Event(
        event_code="EVT904",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    response = client.post(
        f"/api/events/{event.id}/add-seats",
        json={"seats": -10},
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Seats must be a whole number greater than zero"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_user_can_view_their_bookings(client, db_session, customer_token):
    event = Event(
        event_code="EVT1001",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    # Book two tickets
    client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    # Retrieve bookings
    response = client.get(
        "/api/bookings/me",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["tickets"] == 2
    assert response.json()[0]["total_price"] == 1000
    assert response.json()[0]["status"] == "confirmed"
def test_user_can_only_view_their_own_bookings(
    client, db_session, customer_token, admin_token
):
    event = Event(
        event_code="EVT1002",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    # Customer books two tickets
    client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    # Admin books one ticket
    client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 1},
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    # Customer retrieves their bookings
    response = client.get(
        "/api/bookings/me",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["tickets"] == 2

def test_user_can_cancel_their_booking(client, db_session, customer_token):
    event = Event(
        event_code="EVT1101",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    # Book two tickets
    booking_response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    booking_id = booking_response.json()["booking_id"]

    # Cancel the booking
    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 200

    db_session.refresh(event)
    assert event.available_seats == 100

    booking = db_session.query(Booking).filter(
        Booking.id == booking_id
    ).first()

    assert booking.status == "cancelled"
def test_user_cannot_cancel_another_users_booking(
    client, db_session, customer_token, admin_token
):
    event = Event(
        event_code="EVT1102",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    # Customer books two tickets
    booking_response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    booking_id = booking_response.json()["booking_id"]

    # Admin tries to cancel the customer's booking
    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {admin_token}"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "You can only cancel your own bookings"

    db_session.refresh(event)
    assert event.available_seats == 98
def test_user_cannot_cancel_booking_twice(client, db_session, customer_token):
    event = Event(
        event_code="EVT1103",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() + timedelta(days=10),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    booking_response = client.post(
        f"/api/events/{event.id}/book",
        json={"tickets": 2},
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    booking_id = booking_response.json()["booking_id"]

    # First cancellation
    first_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert first_response.status_code == 200

    # Second cancellation
    second_response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Booking is already cancelled"

    db_session.refresh(event)
    assert event.available_seats == 100
def test_user_cannot_cancel_booking_after_event_starts(
    client, db_session, customer_token
):
    event = Event(
        event_code="EVT1104",
        event_name="Python Workshop",
        venue="Mumbai",
        category="Technology",
        event_date=datetime.now() - timedelta(days=1),
        ticket_price=500,
        available_seats=100
    )

    db_session.add(event)
    db_session.commit()
    db_session.refresh(event)

    # Create a booking directly because past events cannot be booked
    booking = Booking(
        user_id=db_session.query(User).filter(
            User.email == "customer@test.com"
        ).first().id,
        event_id=event.id,
        tickets=2,
        total_price=1000,
        booking_date=datetime.now() - timedelta(days=2),
        status="confirmed"
    )

    event.available_seats -= 2

    db_session.add(booking)
    db_session.commit()
    db_session.refresh(booking)

    response = client.post(
        f"/api/bookings/{booking.id}/cancel",
        headers={"Authorization": f"Bearer {customer_token}"}
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot cancel booking after event has started"

    db_session.refresh(event)
    assert event.available_seats == 98