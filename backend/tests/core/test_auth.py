"""Core auth tests - must always pass"""

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.mark.core
def test_health_check():
    """Template health check"""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

@pytest.mark.core
def test_signup_requires_email():
    """Signup should validate email"""
    response = client.post("/api/auth/signup", json={
        "email": "not-an-email",
        "password": "password123",
        "full_name": "Test User"
    })
    assert response.status_code == 422

@pytest.mark.core
def test_login_requires_credentials():
    """Login should require valid credentials"""
    response = client.post("/api/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
