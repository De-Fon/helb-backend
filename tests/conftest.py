import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

from main import app
from database import Base, get_db
from models import User
from auth import hash_password

load_dotenv()

# ─────────────────────────────────────────
# Test Database Setup
# ─────────────────────────────────────────
# We use a SEPARATE test database — never run tests against
# your real database. Tests create and destroy data constantly.

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")
# Add this to your .env:
# TEST_DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/helb_test_db

# Create test database in psql first:
# CREATE DATABASE helb_test_db;

test_engine = create_engine(TEST_DATABASE_URL)

TestSessionLocal = sessionmaker(
    bind=test_engine,
    autocommit=False,
    autoflush=False
)


# ─────────────────────────────────────────
# Override the database dependency
# ─────────────────────────────────────────
# This is the key concept — we tell FastAPI:
# "For tests, use the TEST database instead of the real one"

def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
# dependency_overrides is a dict on the FastAPI app
# It says: "whenever a route asks for get_db, give them override_get_db instead"
# This redirects all DB calls to the test database transparently


# ─────────────────────────────────────────
# Test Client
# ─────────────────────────────────────────
# TestClient wraps our FastAPI app and lets us
# make HTTP requests without actually running a server

@pytest.fixture(scope="session")
def client():
    # Create all tables in test DB
    Base.metadata.create_all(bind=test_engine)
    yield TestClient(app)
    # After ALL tests complete, drop all tables — clean slate
    Base.metadata.drop_all(bind=test_engine)


# ─────────────────────────────────────────
# Database session fixture
# ─────────────────────────────────────────
@pytest.fixture(scope="function")
def db():
    """
    Gives each test its own clean database state.
    scope="function" means this runs fresh for EVERY test.
    """
    Base.metadata.create_all(bind=test_engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # Drop and recreate tables between tests — guaranteed clean state
        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)


# ─────────────────────────────────────────
# Reusable fixtures — pre-built test data
# ─────────────────────────────────────────
@pytest.fixture
def registered_student(client):
    """Creates a student user and returns their credentials."""
    response = client.post("/auth/register", json={
        "username": "teststudent",
        "email":    "student@test.com",
        "password": "TestPass1"
    })
    assert response.status_code == 201
    return {"username": "teststudent", "password": "TestPass1"}


@pytest.fixture
def student_token(client, registered_student):
    """Logs in as student and returns the JWT token."""
    response = client.post("/auth/login", json=registered_student)
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def student_headers(student_token):
    """Returns auth headers for student requests."""
    return {"Authorization": f"Bearer {student_token}"}


@pytest.fixture
def admin_user(db):
    """Creates an admin user directly in the DB."""
    admin = User(
        username = "testadmin",
        email    = "admin@test.com",
        password = hash_password("AdminPass1"),
        role     = "admin",
        is_active = True
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture
def admin_token(client, admin_user):
    """Logs in as admin and returns the JWT token."""
    response = client.post("/auth/login", json={
        "username": "testadmin",
        "password": "AdminPass1"
    })
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def sample_application(client, student_headers):
    """Creates one application and returns the full response."""
    response = client.post("/applications", json={
        "student_name":     "Test Student",
        "national_id":      "11223344",
        "course":           "Computer Science",
        "institution":      "University of Nairobi",
        "amount_requested": 50000
    }, headers=student_headers)
    assert response.status_code == 201
    return response.json()["application"]