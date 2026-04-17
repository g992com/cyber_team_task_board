import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Task, AuditLog


@pytest.fixture(scope="function")
def db_engine():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):
    connection = db_engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session):
    from fastapi.testclient import TestClient
    from app.main import app
    from app.database import get_db
    
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


class TestMCPEndpoints:
    def test_create_task(self, client):
        response = client.post("/mcp/create_task", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True, f"Error: {data.get('error')}"
        assert data["data"]["task_id"] == "TASK-001"

    def test_list_tasks(self, client):
        client.post("/mcp/create_task", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.get("/mcp/list_tasks")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["data"]) == 1

    def test_get_task_detail(self, client):
        client.post("/mcp/create_task", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.get("/mcp/get_task_detail", params={"task_id": "TASK-001"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["task_id"] == "TASK-001"

    def test_claim_task(self, client):
        client.post("/mcp/create_task", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.post("/mcp/claim_task", json={
            "task_id": "TASK-001",
            "by": "developer"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "doing"

    def test_update_task(self, client):
        client.post("/mcp/create_task", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        client.post("/mcp/claim_task", json={
            "task_id": "TASK-001",
            "by": "developer"
        })
        
        response = client.post("/mcp/update_task", json={
            "task_id": "TASK-001",
            "status": "done",
            "by": "developer"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "done"

    def test_get_board_summary(self, client):
        response = client.get("/mcp/get_board_summary")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

    def test_get_policy(self, client):
        response = client.get("/mcp/get_policy")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "version" in data["data"]


class TestRESTEndpoints:
    def test_create_task(self, client):
        response = client.post("/api/tasks", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        assert response.status_code == 200
        assert response.json()["task_id"] == "TASK-001"

    def test_list_tasks(self, client):
        client.post("/api/tasks", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.get("/api/tasks")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1

    def test_get_task(self, client):
        client.post("/api/tasks", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.get("/api/tasks/TASK-001")
        assert response.status_code == 200
        assert response.json()["task_id"] == "TASK-001"

    def test_claim_task(self, client):
        client.post("/api/tasks", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.post("/api/tasks/TASK-001/claim", params={"by": "developer"})
        assert response.status_code == 200
        assert response.json()["status"] == "doing"

    def test_update_task(self, client):
        client.post("/api/tasks", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        client.post("/api/tasks/TASK-001/claim", params={"by": "developer"})
        
        response = client.patch("/api/tasks/TASK-001", params={
            "status": "blocked",
            "by": "developer",
            "blocker": "Waiting for API"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "blocked"
        assert data["blocker"] == "Waiting for API"

    def test_audit_logs(self, client):
        client.post("/api/tasks", json={
            "task_id": "TASK-001",
            "owner_role": "developer",
            "by": "user1",
            "payload": {"title": "Test", "description": "Test task"}
        })
        
        response = client.get("/api/audit-logs")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1

    def test_board_summary(self, client):
        response = client.get("/api/board/summary")
        assert response.status_code == 200

    def test_policy(self, client):
        response = client.get("/api/policy")
        assert response.status_code == 200
