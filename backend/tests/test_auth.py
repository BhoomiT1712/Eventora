import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import get_db
from app.models import User

@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db]=override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()




def test_register_user(client):
    response=client.post(
        "api/auth/register",
        json={
            "full_name":"Test User",
            "email":"test@example.com",
            "password":"password123",
        }
    )
    assert response.status_code==201

def test_register_user_with_existing_email(client):
    user_data={
        "full_name":"Test User",
        "email":"duplicate@example.com",
        "password":"password123"
    }
    first_response=client.post(
        "api/auth/register",
        json=user_data
    )
    second_response=client.post(
        "api/auth/register",
        json=user_data
    )
    assert first_response.status_code==201
    assert second_response.status_code==400
    assert second_response.json()["detail"]=="Email already registered" 
def test_password_is_hashed(client,db_session):
    response=client.post(
        "api/auth/register",
        json={
            "full_name":"Hash Test",
            "email": "hash@example.com",
            "password":"password123"
        }
    )
    stored_user=db_session.query(User).filter(
        User.email=="hash@example.com"
    ).first()
    assert response.status_code==201
    assert stored_user.hashed_password!="password123"