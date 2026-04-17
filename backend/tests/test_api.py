import pytest
from fastapi.testclient import TestClient


class TestMCPAPI:
    """Test MCP Tools API"""
    
    def test_mcp_create_task(self, client: TestClient):
        """Test MCP create_task endpoint"""
        response = client.post(
            "/mcp/tools/create_task",
            params={
                "task_id": "mcp-001",
                "owner": "developer",
                "by": "admin",
                "payload": '{"title": "MCP Task"}'
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["task_id"] == "mcp-001"
    
    def test_mcp_list_tasks(self, client: TestClient):
        """Test MCP list_tasks endpoint"""
        # Create a task first
        client.post(
            "/mcp/tools/create_task",
            params={
                "task_id": "mcp-002",
                "owner": "developer",
                "by": "admin",
                "payload": '{"title": "List Test"}'
            }
        )
        
        response = client.post("/mcp/tools/list_tasks")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["count"] >= 1
    
    def test_mcp_get_task_detail(self, client: TestClient):
        """Test MCP get_task_detail endpoint"""
        # Create a task
        client.post(
            "/mcp/tools/create_task",
            params={
                "task_id": "mcp-003",
                "owner": "developer",
                "by": "admin",
                "payload": '{"title": "Detail Test"}'
            }
        )
        
        response = client.post(
            "/mcp/tools/get_task_detail",
            params={"task_id": "mcp-003"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["task_id"] == "mcp-003"
    
    def test_mcp_claim_task(self, client: TestClient):
        """Test MCP claim_task endpoint"""
        # Create a task
        client.post(
            "/mcp/tools/create_task",
            params={
                "task_id": "mcp-004",
                "owner": "developer",
                "by": "admin",
                "payload": '{"title": "Claim Test"}'
            }
        )
        
        response = client.post(
            "/mcp/tools/claim_task",
            params={"task_id": "mcp-004", "by": "developer"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "doing"
    
    def test_mcp_claim_task_wrong_owner(self, client: TestClient):
        """Test MCP claim_task with wrong owner"""
        # Create a task
        client.post(
            "/mcp/tools/create_task",
            params={
                "task_id": "mcp-005",
                "owner": "backend-dev",
                "by": "admin",
                "payload": '{"title": "Claim Permission Test"}'
            }
        )
        
        response = client.post(
            "/mcp/tools/claim_task",
            params={"task_id": "mcp-005", "by": "frontend-dev"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is False
        assert data["code"] == "PERMISSION_DENIED"
    
    def test_mcp_update_task(self, client: TestClient):
        """Test MCP update_task endpoint"""
        # Create and claim a task
        client.post(
            "/mcp/tools/create_task",
            params={
                "task_id": "mcp-006",
                "owner": "developer",
                "by": "admin",
                "payload": '{"title": "Update Test"}'
            }
        )
        client.post(
            "/mcp/tools/claim_task",
            params={"task_id": "mcp-006", "by": "developer"}
        )
        
        response = client.post(
            "/mcp/tools/update_task",
            params={
                "task_id": "mcp-006",
                "by": "developer",
                "status": "done"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "done"
    
    def test_mcp_get_board_summary(self, client: TestClient):
        """Test MCP get_board_summary endpoint"""
        response = client.post("/mcp/tools/get_board_summary")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "total_tasks" in data["data"]
    
    def test_mcp_get_policy(self, client: TestClient):
        """Test MCP get_policy endpoint"""
        response = client.post("/mcp/tools/get_policy")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "version" in data["data"]
        assert "rules" in data["data"]


class TestRESTAPI:
    """Test REST API for Web UI"""
    
    def test_create_task_rest(self, client: TestClient):
        """Test REST create task endpoint"""
        response = client.post(
            "/api/tasks?by=admin",
            json={
                "task_id": "rest-001",
                "owner_role": "developer",
                "payload": {
                    "title": "REST Task",
                    "description": "Created via REST"
                }
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["task_id"] == "rest-001"
    
    def test_list_tasks_rest(self, client: TestClient):
        """Test REST list tasks endpoint"""
        response = client.get("/api/tasks")
        
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_task_rest(self, client: TestClient):
        """Test REST get task endpoint"""
        # Create task first
        client.post(
            "/api/tasks?by=admin",
            json={
                "task_id": "rest-002",
                "owner_role": "developer",
                "payload": {"title": "Get Test"}
            }
        )
        
        response = client.get("/api/tasks/rest-002")
        
        assert response.status_code == 200
        data = response.json()
        assert data["task_id"] == "rest-002"
    
    def test_get_task_not_found_rest(self, client: TestClient):
        """Test REST get non-existent task"""
        response = client.get("/api/tasks/non-existent")
        
        assert response.status_code == 404
    
    def test_claim_task_rest(self, client: TestClient):
        """Test REST claim task endpoint"""
        # Create task
        client.post(
            "/api/tasks?by=admin",
            json={
                "task_id": "rest-003",
                "owner_role": "developer",
                "payload": {"title": "Claim REST Test"}
            }
        )
        
        response = client.post(
            "/api/tasks/rest-003/claim",
            json={"by": "developer"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "doing"
    
    def test_update_task_rest(self, client: TestClient):
        """Test REST update task endpoint"""
        # Create and claim
        client.post(
            "/api/tasks?by=admin",
            json={
                "task_id": "rest-004",
                "owner_role": "developer",
                "payload": {"title": "Update REST Test"}
            }
        )
        client.post(
            "/api/tasks/rest-004/claim",
            json={"by": "developer"}
        )
        
        response = client.patch(
            "/api/tasks/rest-004",
            json={
                "by": "developer",
                "status": "blocked",
                "blocker": "API issue"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "blocked"
        assert data["blocker"] == "API issue"
    
    def test_get_board_summary_rest(self, client: TestClient):
        """Test REST board summary endpoint"""
        response = client.get("/api/board/summary")
        
        assert response.status_code == 200
        assert "total_tasks" in response.json()
    
    def test_get_audit_logs_rest(self, client: TestClient):
        """Test REST audit logs endpoint"""
        response = client.get("/api/audit-logs")
        
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_get_supervision_alerts_rest(self, client: TestClient):
        """Test REST supervision alerts endpoint"""
        response = client.get("/api/supervision/alerts")
        
        assert response.status_code == 200
        assert "alerts" in response.json()
        assert "summary" in response.json()
