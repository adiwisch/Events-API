import time
import requests
import pytest
from tests.conftest import BASE_URL


# --- Happy Path ---

def test_health_endpoint_returns_healthy():
    response = requests.get(f"{BASE_URL}/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_user_creates_new_user():
    username = f"testuser_{int(time.time() * 1000)}"
    response = requests.post(f"{BASE_URL}/api/auth/register", json={"username": username, "password": "pass123"})
    assert response.status_code == 201
    assert response.json()["user"]["username"] == username


def test_login_returns_jwt_token():
    username = f"testuser_{int(time.time() * 1000)}"
    requests.post(f"{BASE_URL}/api/auth/register", json={"username": username, "password": "pass123"})
    response = requests.post(f"{BASE_URL}/api/auth/login", json={"username": username, "password": "pass123"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_create_public_event_succeeds_with_token(auth_token):
    payload = {
        "title": "Test Event",
        "date": "2027-06-01T18:00:00",
        "is_public": True
    }
    response = requests.post(
        f"{BASE_URL}/api/events",
        json=payload,
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Test Event"


def test_rsvp_to_public_event_without_token(auth_token):
    event = requests.post(
        f"{BASE_URL}/api/events",
        json={"title": "Public Event", "date": "2027-07-01T10:00:00", "is_public": True},
        headers={"Authorization": f"Bearer {auth_token}"}
    ).json()
    response = requests.post(f"{BASE_URL}/api/rsvps/event/{event['id']}", json={"attending": True})
    assert response.status_code == 201


# --- Fehler- / Grenzfalltests ---

def test_duplicate_username_returns_400():
    username = f"testuser_{int(time.time() * 1000)}"
    requests.post(f"{BASE_URL}/api/auth/register", json={"username": username, "password": "pass123"})
    response = requests.post(f"{BASE_URL}/api/auth/register", json={"username": username, "password": "pass123"})
    assert response.status_code == 400


def test_create_event_without_auth_returns_401():
    response = requests.post(
        f"{BASE_URL}/api/events",
        json={"title": "Unauthorized Event", "date": "2027-08-01T10:00:00"}
    )
    assert response.status_code == 401


def test_rsvp_to_private_event_without_auth_returns_401(auth_token):
    event = requests.post(
        f"{BASE_URL}/api/events",
        json={"title": "Private Event", "date": "2027-09-01T10:00:00", "is_public": False},
        headers={"Authorization": f"Bearer {auth_token}"}
    ).json()
    response = requests.post(f"{BASE_URL}/api/rsvps/event/{event['id']}", json={"attending": True})
    assert response.status_code == 401
