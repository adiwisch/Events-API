import time
import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture
def unique_username():
    return f"testuser_{int(time.time() * 1000)}"


@pytest.fixture
def auth_token(unique_username):
    password = "testpassword123"
    requests.post(f"{BASE_URL}/api/auth/register", json={"username": unique_username, "password": password})
    response = requests.post(f"{BASE_URL}/api/auth/login", json={"username": unique_username, "password": password})
    return response.json()["access_token"]
