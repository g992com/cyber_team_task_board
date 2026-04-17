import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.services import TaskService, TaskServiceError, PermissionError, ValidationError, StaleTaskError
from app.models import TaskStatus, TaskDB


class TestCreateTask:
    def test_create_task_success(self, db: Session):
        """Test successful task creation"""
        task = TaskService.create_task(
            db=db,
            task_id="test-001",
            owner_role="full-stack-developer",
            by="admin",
            phase="sprint-1",
            payload={
                "title": "Test Task",
                "description": "Test description",
                "priority": "high"
            }
        )
        
        assert task["task_id"] == "test-001"
        assert task["owner_role"] == "full-stack-developer"
        assert task["status"] == "todo"
        assert task["payload"]["title"] == "Test Task"
        assert task["markdown"] is not None
        db.commit()
    
    def test_create_task_duplicate_without_force(self, db: Session):
        """Test creating duplicate task without force flag"""
        TaskService.create_task(
            db=db,
            task_id="test-002",
            owner_role="developer",
            by="admin",
            payload={"title": "Original Task"}
        )
        db.commit()
        
        with pytest.raises(TaskServiceError) as exc_info:
            TaskService.create_task(
                db=db,
                task_id="test-002",
                owner_role="developer",
                by="admin",
                payload={"title": "Duplicate Task"}
            )
        
        assert exc_info.value.code == "TASK_EXISTS"
    
    def test_create_task_duplicate_with_force(self, db: Session):
        """Test creating duplicate task with force flag"""
        TaskService.create_task(
            db=db,
            task_id="test-003",
            owner_role="developer",
            by="admin",
            payload={"title": "Original Task"}
        )
        db.commit()
        
        task = TaskService.create_task(
            db=db,
            task_id="test-003",
            owner_role="full-stack-developer",
            by="admin",
            payload={"title": "Updated Task"},
            force=True
        )
        
        assert task["owner_role"] == "full-stack-developer"
        assert task["payload"]["title"] == "Updated Task"
        db.commit()
    
    def test_create_task_invalid_payload(self, db: Session):
        """Test creating task with invalid payload - missing title"""
        # When payload is empty or missing title, it should create with default title
        task = TaskService.create_task(
            db=db,
            task_id="test-004",
            owner_role="developer",
            by="admin",
            payload={}  # Missing title - should use default
        )
        
        # Service creates with default title when missing
        assert task["task_id"] == "test-004"
        db.commit()


class TestClaimTask:
    def test_claim_task_success(self, db: Session):
        """Test successful task claim"""
        TaskService.create_task(
            db=db,
            task_id="test-005",
            owner_role="full-stack-developer",
            by="admin",
            payload={"title": "Claimable Task"}
        )
        db.commit()
        
        task = TaskService.claim_task(db, "test-005", "full-stack-developer")
        
        assert task["status"] == "doing"
        assert task["claimed_by"] == "full-stack-developer"
        assert task["claimed_at"] is not None
        db.commit()
    
    def test_claim_task_wrong_owner(self, db: Session):
        """Test claiming task by non-owner"""
        TaskService.create_task(
            db=db,
            task_id="test-006",
            owner_role="backend-developer",
            by="admin",
            payload={"title": "Backend Task"}
        )
        db.commit()
        
        with pytest.raises(PermissionError) as exc_info:
            TaskService.claim_task(db, "test-006", "frontend-developer")
        
        assert exc_info.value.code == "PERMISSION_DENIED"
    
    def test_claim_task_wrong_status(self, db: Session):
        """Test claiming task not in todo status"""
        TaskService.create_task(
            db=db,
            task_id="test-007",
            owner_role="developer",
            by="admin",
            payload={"title": "Already Doing"}
        )
        db.commit()
        
        # First claim
        TaskService.claim_task(db, "test-007", "developer")
        db.commit()
        
        # Try to claim again
        with pytest.raises(TaskServiceError) as exc_info:
            TaskService.claim_task(db, "test-007", "developer")
        
        assert "status" in exc_info.value.message.lower()
    
    def test_claim_task_stale(self, db: Session):
        """Test claiming stale task fails"""
        task = TaskService.create_task(
            db=db,
            task_id="test-008",
            owner_role="developer",
            by="admin",
            payload={"title": "Stale Task"}
        )
        db.commit()
        
        # Manually make task stale by updating payload without updating markdown
        db_task = db.query(TaskDB).filter(TaskDB.task_id == "test-008").first()
        db_task.payload_updated_at = datetime.utcnow() + timedelta(hours=1)
        db.commit()
        
        with pytest.raises(StaleTaskError) as exc_info:
            TaskService.claim_task(db, "test-008", "developer")
        
        assert "stale" in exc_info.value.message.lower()


class TestUpdateTask:
    def test_update_task_to_blocked_requires_blocker(self, db: Session):
        """Test updating to blocked status requires blocker"""
        TaskService.create_task(
            db=db,
            task_id="test-009",
            owner_role="developer",
            by="admin",
            payload={"title": "Task to Block"}
        )
        db.commit()
        
        # Claim first
        TaskService.claim_task(db, "test-009", "developer")
        db.commit()
        
        # Try to block without blocker
        with pytest.raises(ValidationError) as exc_info:
            TaskService.update_task(db, "test-009", "developer", status="blocked")
        
        assert "blocker" in exc_info.value.message.lower()
    
    def test_update_task_to_blocked_success(self, db: Session):
        """Test successful block with blocker"""
        TaskService.create_task(
            db=db,
            task_id="test-010",
            owner_role="developer",
            by="admin",
            payload={"title": "Task to Block"}
        )
        db.commit()
        
        TaskService.claim_task(db, "test-010", "developer")
        db.commit()
        
        task = TaskService.update_task(
            db, "test-010", "developer",
            status="blocked",
            blocker="Waiting for API documentation"
        )
        
        assert task["status"] == "blocked"
        assert task["blocker"] == "Waiting for API documentation"
        db.commit()
    
    def test_update_task_add_result(self, db: Session):
        """Test adding result link"""
        TaskService.create_task(
            db=db,
            task_id="test-011",
            owner_role="developer",
            by="admin",
            payload={"title": "Task with Results"}
        )
        db.commit()
        
        task = TaskService.update_task(
            db, "test-011", "developer",
            add_result="https://github.com/example/pr/123"
        )
        
        assert "https://github.com/example/pr/123" in task["result_links"]
        db.commit()
    
    def test_update_task_conditional_approval_creates_rereview(self, db: Session):
        """Test conditional approval creates re-review task"""
        TaskService.create_task(
            db=db,
            task_id="test-012",
            owner_role="full-stack-developer",
            by="admin",
            phase="sprint-2",
            payload={"title": "Task for Conditional Approval"}
        )
        db.commit()
        
        TaskService.claim_task(db, "test-012", "full-stack-developer")
        db.commit()
        
        task = TaskService.update_task(
            db, "test-012", "full-stack-developer",
            status="conditional_approval"
        )
        
        assert task["status"] == "conditional_approval"
        
        # Check re-review task was created
        rereview = db.query(TaskDB).filter(
            TaskDB.task_id.like("test-012-rereview-%")
        ).first()
        
        assert rereview is not None
        assert rereview.status == "todo"
        assert rereview.owner_role == "full-stack-developer"
        assert rereview.phase_id == "sprint-2"
        db.commit()


class TestListAndGet:
    def test_list_tasks_with_filters(self, db: Session):
        """Test listing tasks with filters"""
        # Create tasks
        TaskService.create_task(
            db=db,
            task_id="list-001",
            owner_role="backend",
            by="admin",
            payload={"title": "Backend Task 1"}
        )
        TaskService.create_task(
            db=db,
            task_id="list-002",
            owner_role="frontend",
            by="admin",
            payload={"title": "Frontend Task 1"}
        )
        TaskService.create_task(
            db=db,
            task_id="list-003",
            owner_role="backend",
            by="admin",
            phase="sprint-1",
            payload={"title": "Backend Task 2"}
        )
        db.commit()
        
        # Filter by role
        backend_tasks = TaskService.list_tasks(db, role="backend")
        assert len(backend_tasks) == 2
        
        # Filter by phase
        sprint_tasks = TaskService.list_tasks(db, phase="sprint-1")
        assert len(sprint_tasks) == 1
        assert sprint_tasks[0]["task_id"] == "list-003"
    
    def test_get_task_not_found(self, db: Session):
        """Test getting non-existent task"""
        task = TaskService.get_task(db, "non-existent")
        assert task is None


class TestBoardSummary:
    def test_get_board_summary(self, db: Session):
        """Test board summary"""
        # Create tasks with different statuses
        TaskService.create_task(
            db=db,
            task_id="sum-001",
            owner_role="full-stack-developer",
            by="admin",
            payload={"title": "Task 1"}
        )
        TaskService.create_task(
            db=db,
            task_id="sum-002",
            owner_role="full-stack-developer",
            by="admin",
            payload={"title": "Task 2"}
        )
        TaskService.create_task(
            db=db,
            task_id="sum-003",
            owner_role="backend",
            by="admin",
            payload={"title": "Task 3"}
        )
        db.commit()
        
        # Claim one task
        TaskService.claim_task(db, "sum-001", "full-stack-developer")
        db.commit()
        
        summary = TaskService.get_board_summary(db)
        
        assert summary["total_tasks"] == 3
        assert summary["by_status"]["todo"] == 2
        assert summary["by_status"]["doing"] == 1
        assert summary["by_role"]["full-stack-developer"] == 2
        assert summary["by_role"]["backend"] == 1
        assert summary["full_stack_developer_doing_count"] == 1


class TestPolicy:
    def test_get_policy(self, db: Session):
        """Test getting policy"""
        policy = TaskService.get_policy()
        
        assert policy["version"] == "1.0.0"
        assert "todo" in policy["valid_statuses"]
        assert "claim" in policy["rules"]
        assert policy["rules"]["claim"]["requires_owner"] is True
