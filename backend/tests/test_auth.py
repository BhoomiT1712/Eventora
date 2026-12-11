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

def test_login_user(client):
    user_data={
        "full_name":"Login Test",
        "email":"login@example.com",
        "password":"password123"

    }
    client.post("/api/auth/register",json=user_data)
    response=client.post(
        "/api/auth/login",
        json={
            "email":"login@example.com",
            "password":"password123"
        }
    )
    assert response.status_code==200
    assert "access_token" in response.json()
    assert response.json()["token_type"]=="bearer"

def test_login_with_incorrect_password(client):
    client.post(
        "/api/auth/register",
        json={
            "full_name":"Login Test",
            "email":"wrongpass@example.com",
            "password":"password123"

        }
    )
    response=client.post(
        "/api/auth/login",
        json={
            "email":"wrongpass@example.com",
            "password":"wrongpassword"
        }
    )
    assert response.status_code==401
    assert response.json()["detail"]=="Invalid email or password"

def test_login_with_unregistered_email(client):
    response=client.post(
        "/api/auth/login",
        json={
            "email":"unknown@example.com",
            "password":"password123"
        }
    )
    assert response.status_code==401
    assert response.json()["detail"]=="Invalid email or password"   