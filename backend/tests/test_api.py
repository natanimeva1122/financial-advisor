"""
Basic API tests. Run with: pytest tests/ -v
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Use in-memory SQLite for tests
SQLALCHEMY_TEST_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


# ── Auth Tests ────────────────────────────────────────────────────────────────

def test_register():
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "testpass123",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "test@example.com"


def test_register_duplicate_email():
    client.post("/auth/register", json={"email": "dup@example.com", "password": "pass123"})
    response = client.post("/auth/register", json={"email": "dup@example.com", "password": "pass456"})
    assert response.status_code == 400


def test_login():
    client.post("/auth/register", json={"email": "login@example.com", "password": "mypassword"})
    response = client.post("/auth/login", data={"username": "login@example.com", "password": "mypassword"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password():
    client.post("/auth/register", json={"email": "wrong@example.com", "password": "correct"})
    response = client.post("/auth/login", data={"username": "wrong@example.com", "password": "wrong"})
    assert response.status_code == 400


def test_me_requires_auth():
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_with_token():
    r = client.post("/auth/register", json={"email": "me@example.com", "password": "pass", "full_name": "Me"})
    token = r.json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["full_name"] == "Me"


# ── Transaction Tests ─────────────────────────────────────────────────────────

def _get_token(email="txn@example.com"):
    r = client.post("/auth/register", json={"email": email, "password": "pass"})
    if r.status_code != 201:
        r = client.post("/auth/login", data={"username": email, "password": "pass"})
    return r.json()["access_token"]


def test_transactions_empty():
    token = _get_token("empty@example.com")
    r = client.get("/transactions/", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["total"] == 0


def test_analytics_summary():
    token = _get_token("analytics@example.com")
    r = client.get("/analytics/summary", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert "total_expenses" in r.json()


def test_health():
    assert client.get("/health").status_code == 200
