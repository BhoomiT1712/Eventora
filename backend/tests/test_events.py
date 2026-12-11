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
