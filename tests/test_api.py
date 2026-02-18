"""Tests for Task Management API."""
import pytest
import sys
sys.path.insert(0, "/Users/ursacohen/.openclaw/workspace/projects/task-api/")

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import models
from database import Base, get_db
from main import app

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override database
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

# Create test tables
Base.metadata.create_all(bind=engine)

client = TestClient(app)


@pytest.fixture
def test_user():
    """Create a test user."""
    response = client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    return response.json()


@pytest.fixture
def auth_token(test_user):
    """Get auth token for test user."""
    response = client.post("/auth/login", data={
        "username": "test@example.com",
        "password": "testpassword123"
    })
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """Get auth headers."""
    return {"Authorization": f"Bearer {auth_token}"}


class TestAuth:
    """Test authentication endpoints."""
    
    def test_register_user(self):
        response = client.post("/auth/register", json={
            "email": "new@example.com",
            "password": "newpassword123"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "new@example.com"
        assert data["is_active"] == True
    
    def test_login_user(self, test_user):
        response = client.post("/auth/login", data={
            "username": "test@example.com",
            "password": "testpassword123"
        })
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_get_me(self, auth_headers):
        response = client.get("/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "test@example.com"


class TestTasks:
    """Test task endpoints."""
    
    @pytest.fixture
    def sample_task(self, auth_headers):
        """Create a sample task."""
        response = client.post("/tasks", headers=auth_headers, json={
            "title": "Test Task",
            "description": "Test description",
            "status": "todo",
            "priority": "medium"
        })
        return response.json()
    
    def test_create_task(self, auth_headers):
        response = client.post("/tasks", headers=auth_headers, json={
            "title": "New Task",
            "description": "Do something",
            "status": "todo",
            "priority": "high"
        })
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Task"
        assert data["priority"] == "high"
    
    def test_get_tasks(self, auth_headers, sample_task):
        response = client.get("/tasks", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
    
    def test_get_single_task(self, auth_headers, sample_task):
        task_id = sample_task["id"]
        response = client.get(f"/tasks/{task_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Test Task"
    
    def test_update_task(self, auth_headers, sample_task):
        task_id = sample_task["id"]
        response = client.put(f"/tasks/{task_id}", headers=auth_headers, json={
            "title": "Updated Task",
            "status": "in_progress"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Task"
        assert data["status"] == "in_progress"
    
    def test_delete_task(self, auth_headers, sample_task):
        task_id = sample_task["id"]
        response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
        assert response.status_code == 204
        
        # Verify deleted
        response = client.get(f"/tasks/{task_id}", headers=auth_headers)
        assert response.status_code == 404
    
    def test_mark_task_complete(self, auth_headers, sample_task):
        task_id = sample_task["id"]
        response = client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "done"
    
    def test_mark_task_incomplete(self, auth_headers, sample_task):
        task_id = sample_task["id"]
        # First mark complete
        client.patch(f"/tasks/{task_id}/complete", headers=auth_headers)
        
        # Then mark incomplete
        response = client.patch(f"/tasks/{task_id}/incomplete", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "todo"
    
    def test_task_filtering(self, auth_headers):
        # Create tasks with different statuses
        client.post("/tasks", headers=auth_headers, json={
            "title": "Done Task",
            "status": "todo",
            "priority": "high"
        })
        
        # Test filtering
        response = client.get("/tasks?priority=high", headers=auth_headers)
        assert response.status_code == 200
        
        response = client.get("/tasks?status=todo", headers=auth_headers)
        assert response.status_code == 200
    
    def test_unauthorized_access(self):
        # Try to access without auth
        response = client.get("/tasks")
        assert response.status_code == 401
