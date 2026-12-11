from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
import pytest
from datetime import datetime, timedelta
from app.models import Event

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
def test_create_event(client, db_session):
    event_data = {
        "event_code": "EVT002",
        "event_name": "Java Workshop",
        "venue": "Mumbai",
        "category": "Technology",
        "event_date": "2027-01-15T10:00:00",
        "ticket_price": 500,
        "available_seats": 100
    }

    response = client.post("/api/events", json=event_data)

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
def test_update_event(client, db_session):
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
        "event_name": "Advanced Python Workshop",
        "venue": "Pune",
        "category": "Programming",
        "event_date": "2027-02-15T10:00:00",
        "ticket_price": 750,
        "available_seats": 150
    }

    response = client.put(
        f"/api/events/{event.id}",
        json=updated_data
    )

    assert response.status_code == 200

    db_session.refresh(event)

    assert event.event_name == "Advanced Python Workshop"
    assert event.venue == "Pune"
    assert event.category == "Programming"
    assert event.ticket_price == 750
    assert event.available_seats == 150
def test_update_nonexistent_event(client):
    updated_data = {
        "event_name": "Advanced Python Workshop",
        "venue": "Pune",
        "category": "Programming",
        "event_date": "2027-02-15T10:00:00",
        "ticket_price": 750,
        "available_seats": 150
    }

    response = client.put(
        "/api/events/9999",
        json=updated_data
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"
def test_delete_event(client, db_session):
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

    response = client.delete(f"/api/events/{event.id}")

    assert response.status_code == 200

    deleted_event = db_session.query(Event).filter(
        Event.id == event.id
    ).first()

    assert deleted_event is None
def test_delete_nonexistent_event(client):
    response = client.delete("/api/events/9999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"