import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Task, TaskStatus, AuditLog
from app.services import TaskService, TaskServiceError
from app.schemas import TaskCreate, TaskClaim, TaskUpdate


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def service(db_session):
    return TaskService(db_session)


class TestCreateTask:
    def test_create_task_success(self, service):
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        task = service.create_task(data)
        
        assert task.task_id == "TASK-001"
        assert task.owner_role == "developer"
        assert task.status == TaskStatus.TODO
        assert task.payload["title"] == "Test Task"
        assert task.markdown is not None
        assert "# Test Task" in task.markdown

    def test_create_task_duplicate_without_force(self, service):
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(data)
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.create_task(data)
        assert exc_info.value.code == "TASK_EXISTS"

    def test_create_task_duplicate_with_force(self, service):
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(data)
        
        data2 = TaskCreate(
            task_id="TASK-001",
            owner_role="tester",
            by="user2",
            payload={"title": "Updated Task", "description": "Updated"},
            force=True
        )
        task = service.create_task(data2)
        
        assert task.owner_role == "tester"
        assert task.payload["title"] == "Updated Task"

    def test_create_task_invalid_payload(self, service):
        data = TaskCreate(
            task_id="TASK-002",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task"}
        )
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.create_task(data)
        assert exc_info.value.code == "INVALID_PAYLOAD"


class TestClaimTask:
    def test_claim_task_success(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        task = service.claim_task(claim_data)
        
        assert task.status == TaskStatus.DOING

    def test_claim_task_permission_denied(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="tester")
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.claim_task(claim_data)
        assert exc_info.value.code == "PERMISSION_DENIED"

    def test_claim_task_invalid_status(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        task = service.create_task(create_data)
        
        task.status = TaskStatus.DOING
        service.db.commit()
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.claim_task(claim_data)
        assert exc_info.value.code == "INVALID_STATUS"

    def test_claim_task_with_placeholder(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        task = service.create_task(create_data)
        
        task.markdown = "# <placeholder> Task"
        service.db.commit()
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.claim_task(claim_data)
        assert exc_info.value.code == "HAS_PLACEHOLDER"


class TestUpdateTask:
    def test_update_task_to_blocked(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        service.claim_task(claim_data)
        
        update_data = TaskUpdate(
            task_id="TASK-001",
            status=TaskStatus.BLOCKED,
            by="developer",
            blocker="Waiting for API"
        )
        task = service.update_task(update_data)
        
        assert task.status == TaskStatus.BLOCKED
        assert task.blocker == "Waiting for API"

    def test_update_task_blocked_without_blocker(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        service.claim_task(claim_data)
        
        update_data = TaskUpdate(
            task_id="TASK-001",
            status=TaskStatus.BLOCKED,
            by="developer"
        )
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.update_task(update_data)
        assert exc_info.value.code == "BLOCKER_REQUIRED"

    def test_update_task_to_done_with_result(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        service.claim_task(claim_data)
        
        update_data = TaskUpdate(
            task_id="TASK-001",
            status=TaskStatus.DONE,
            by="developer",
            add_result="https://github.com/pr/123"
        )
        task = service.update_task(update_data)
        
        assert task.status == TaskStatus.DONE
        assert "https://github.com/pr/123" in task.result_links

    def test_update_task_conditional_approval_creates_rereview(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        service.claim_task(claim_data)
        
        update_data = TaskUpdate(
            task_id="TASK-001",
            status=TaskStatus.CONDITIONAL_APPROVAL,
            by="developer"
        )
        task = service.update_task(update_data)
        
        assert task.status == TaskStatus.CONDITIONAL_APPROVAL
        
        rereview = service.get_task("TASK-001-rereview")
        assert rereview is not None
        assert rereview.status == TaskStatus.TODO
        assert rereview.owner_role == "developer"


class TestPermission:
    def test_admin_can_claim_any_task(self, service):
        create_data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(create_data)
        
        claim_data = TaskClaim(task_id="TASK-001", by="admin")
        task = service.claim_task(claim_data)
        
        assert task.status == TaskStatus.DOING


class TestAuditLog:
    def test_audit_log_created_on_create(self, service, db_session):
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(data)
        
        logs = db_session.query(AuditLog).filter(AuditLog.target == "TASK-001").all()
        assert len(logs) >= 1
        assert logs[0].action == "create_task"
        assert logs[0].result == "success"

    def test_audit_log_on_failure(self, service, db_session):
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        service.create_task(data)
        
        try:
            service.create_task(data)
        except TaskServiceError:
            pass
        
        logs = db_session.query(AuditLog).filter(
            AuditLog.target == "TASK-001",
            AuditLog.action == "create_task"
        ).all()
        
        failed_logs = [l for l in logs if l.result == "failed"]
        assert len(failed_logs) >= 1


class TestBoardSummary:
    def test_board_summary(self, service):
        for i in range(3):
            data = TaskCreate(
                task_id=f"TASK-{i:03d}",
                owner_role="developer",
                by="user1",
                payload={"title": f"Task {i}", "description": "Test"}
            )
            service.create_task(data)
        
        summary = service.get_board_summary()
        
        assert summary["total_tasks"] == 3
        assert summary["by_status"]["todo"] == 3
        assert summary["by_role"]["developer"] == 3


class TestCardStale:
    def test_stale_card_cannot_claim(self, service):
        from datetime import datetime, timedelta
        
        data = TaskCreate(
            task_id="TASK-001",
            owner_role="developer",
            by="user1",
            payload={"title": "Test Task", "description": "A test task"}
        )
        task = service.create_task(data)
        
        task.payload_updated_at = datetime.utcnow() + timedelta(hours=1)
        task.markdown_updated_at = datetime.utcnow()
        service.db.commit()
        
        claim_data = TaskClaim(task_id="TASK-001", by="developer")
        
        with pytest.raises(TaskServiceError) as exc_info:
            service.claim_task(claim_data)
        assert exc_info.value.code == "CARD_STALE"
