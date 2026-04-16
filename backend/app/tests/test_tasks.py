import pytest
import threading
import time
from datetime import datetime, timedelta

from ..models.task import Task, TaskStatus
from ..services.task_service import TaskService
from ..schemas.task import TaskCreate, TaskUpdate


class TestTaskLifecycle:
    def test_lifecycle_create_list_claim_update(self, db):
        service = TaskService(db)
        
        task_id = "test-lifecycle-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            phase_id="phase-1",
            payload={"title": "Test Task", "description": "Test Description"},
            markdown="# Test Task\n\nTest Description",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        assert task.id == task_id
        assert task.status == TaskStatus.TODO
        
        tasks = service.list_tasks()
        assert len(tasks) >= 1
        
        task, err = service.claim_task(task_id, "full-stack-developer")
        assert err is None
        assert task.status == TaskStatus.DOING
        assert task.claimed_by == "full-stack-developer"
        
        task, err = service.update_task(TaskUpdate(
            task_id=task_id,
            status=TaskStatus.BLOCKED,
            by="full-stack-developer",
            blocker="Waiting for dependency",
        ))
        assert err is None
        assert task.status == TaskStatus.BLOCKED
        assert task.blocker == "Waiting for dependency"
        
        task, err = service.update_task(TaskUpdate(
            task_id=task_id,
            status=TaskStatus.DONE,
            by="full-stack-developer",
            add_result="https://example.com/result",
        ))
        assert err is None
        assert task.status == TaskStatus.DONE
        assert len(task.result_links) == 1


class TestConditionalApproval:
    def test_conditional_approval_creates_review(self, db):
        service = TaskService(db)
        
        task_id = "test-conditional-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        
        task, err = service.update_task(TaskUpdate(
            task_id=task_id,
            status=TaskStatus.CONDITIONAL_APPROVAL,
            by="full-stack-developer",
        ))
        assert err is None
        assert task.status == TaskStatus.CONDITIONAL_APPROVAL
        
        review_task = service.get_task(f"{task_id}-review")
        assert review_task is not None
        assert review_task.is_review_task == 1
        assert review_task.status == TaskStatus.TODO
        assert review_task.parent_task_id == task_id
        
        tasks = service.list_tasks()
        assert len([t for t in tasks if t.is_review_task]) >= 1


class TestPermissionCheck:
    def test_non_owner_cannot_update(self, db):
        service = TaskService(db)
        
        task_id = "test-permission-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        
        task, err = service.claim_task(task_id, "backend-developer")
        assert err is not None
        assert "Permission denied" in err
        
        task, err = service.update_task(TaskUpdate(
            task_id=task_id,
            status=TaskStatus.DONE,
            by="backend-developer",
        ))
        assert err is not None
        assert "Permission denied" in err
        
        task = service.get_task(task_id)
        assert task.status == TaskStatus.TODO


class TestStaleCardCheck:
    def test_stale_card_cannot_be_claimed(self, db):
        service = TaskService(db)
        
        task_id = "test-stale-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        
        task.payload_updated_at = datetime.utcnow() + timedelta(hours=1)
        db.commit()
        
        assert task.is_stale == True
        
        task, err = service.claim_task(task_id, "full-stack-developer")
        assert err is not None
        assert "stale" in err.lower()


class TestConcurrentUpdates:
    def test_concurrent_claim_no_corruption(self, db):
        service = TaskService(db)
        
        task_id = "test-concurrent-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        
        results = []
        
        def try_claim(who):
            local_service = TaskService(db)
            task, err = local_service.claim_task(task_id, who)
            results.append((who, task, err))
        
        t1 = threading.Thread(target=try_claim, args=("full-stack-developer",))
        t2 = threading.Thread(target=try_claim, args=("full-stack-developer",))
        
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        
        success_count = sum(1 for r in results if r[1] is not None)
        error_count = sum(1 for r in results if r[2] is not None)
        
        assert success_count == 1
        assert error_count == 1
        
        final_task = service.get_task(task_id)
        assert final_task.status == TaskStatus.DOING
        assert final_task.claimed_by == "full-stack-developer"


class TestValidationRules:
    def test_blocked_requires_blocker(self, db):
        service = TaskService(db)
        
        task_id = "test-blocker-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        
        task, err = service.update_task(TaskUpdate(
            task_id=task_id,
            status=TaskStatus.BLOCKED,
            by="full-stack-developer",
            blocker=None,
        ))
        assert err is not None
        assert "blocker must be provided" in err.lower()

    def test_placeholder_rejection(self, db):
        service = TaskService(db)
        
        task_id = "test-placeholder-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="system",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test <placeholder>",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        assert task.has_placeholders() == True
        
        task, err = service.claim_task(task_id, "full-stack-developer")
        assert err is not None
        assert "placeholders" in err.lower()


class TestAuditLog:
    def test_all_actions_are_audited(self, db):
        service = TaskService(db)
        audit_service = service.audit_service
        
        task_id = "test-audit-001"
        create_data = TaskCreate(
            task_id=task_id,
            owner_role="full-stack-developer",
            by="tester",
            payload={"title": "Test", "description": "Test"},
            markdown="# Test",
        )
        
        task, err = service.create_task(create_data)
        assert err is None
        
        task, err = service.claim_task(task_id, "full-stack-developer")
        assert err is None
        
        logs = audit_service.get_logs()
        create_log = next((l for l in logs if l.action == "create_task"), None)
        claim_log = next((l for l in logs if l.action == "claim_task"), None)
        
        assert create_log is not None
        assert create_log.who == "tester"
        assert create_log.result == "success"
        
        assert claim_log is not None
        assert claim_log.who == "full-stack-developer"
        assert claim_log.target == task_id
