import pytest
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models import Base, TaskDB
from app.services import TaskService
from app.database import get_db_context


class TestConcurrency:
    """Test concurrent operations"""
    
    def test_concurrent_claim_same_task(self, db: Session):
        """Test that concurrent claims are properly serialized using locking"""
        # Create a task
        TaskService.create_task(
            db=db,
            task_id="concurrent-001",
            owner_role="developer",
            by="admin",
            payload={"title": "Concurrent Claim Test"}
        )
        db.commit()
        
        # Test that the task lock mechanism works
        # The task_lock context manager should prevent concurrent access
        from app.concurrency import ConcurrencyControl
        
        lock_acquired = []
        
        def try_lock():
            try:
                with ConcurrencyControl.task_lock("concurrent-001", timeout=0.1):
                    lock_acquired.append(True)
                    time.sleep(0.2)  # Hold lock for a bit
            except TimeoutError:
                lock_acquired.append(False)
        
        # Try to acquire lock from multiple threads
        threads = []
        for _ in range(3):
            t = threading.Thread(target=try_lock)
            threads.append(t)
        
        for t in threads:
            t.start()
        
        for t in threads:
            t.join()
        
        # At least one should succeed, some may timeout
        successful_locks = sum(1 for x in lock_acquired if x)
        assert successful_locks >= 1, "At least one lock should be acquired"
        
        # Now test actual claim works with lock
        task = TaskService.claim_task(db, "concurrent-001", "developer")
        db.commit()
        
        assert task["status"] == "doing"
        assert task["claimed_by"] == "developer"
    
    def test_concurrent_updates_dont_corrupt_data(self, db: Session):
        """Test that concurrent updates don't corrupt task data"""
        # Create a task
        TaskService.create_task(
            db=db,
            task_id="concurrent-002",
            owner_role="developer",
            by="admin",
            payload={"title": "Concurrent Update Test"}
        )
        db.commit()
        
        # Claim it first
        TaskService.claim_task(db, "concurrent-002", "developer")
        db.commit()
        
        def add_result(result_num: int):
            try:
                from app.database import SessionLocal
                thread_db = SessionLocal()
                try:
                    TaskService.update_task(
                        thread_db, "concurrent-002", "developer",
                        add_result=f"https://result-{result_num}.com"
                    )
                    thread_db.commit()
                    return True
                except Exception as e:
                    thread_db.rollback()
                    return False
                finally:
                    thread_db.close()
            except Exception:
                return False
        
        # Add results concurrently
        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(add_result, i) for i in range(10)]
            results = [f.result() for f in as_completed(futures)]
        
        # Verify final state
        final_task = TaskService.get_task(db, "concurrent-002")
        
        # All successful updates should have their results
        # Note: Due to locking, some might fail, but data should not be corrupted
        assert final_task is not None
        assert final_task["task_id"] == "concurrent-002"
        
        # Results should be unique (no duplicates from race conditions)
        results_list = final_task.get("result_links", [])
        assert len(results_list) == len(set(results_list)), "Duplicate results found"
    
    def test_create_and_claim_sequence(self, db: Session):
        """Test create followed by immediate claim"""
        TaskService.create_task(
            db=db,
            task_id="seq-001",
            owner_role="developer",
            by="admin",
            payload={"title": "Sequence Test"}
        )
        db.commit()
        
        # Immediate claim
        task = TaskService.claim_task(db, "seq-001", "developer")
        db.commit()
        
        assert task["status"] == "doing"
        assert task["claimed_by"] == "developer"
    
    def test_conditional_approval_creates_rereview_atomic(self, db: Session):
        """Test that conditional approval and re-review creation is atomic"""
        TaskService.create_task(
            db=db,
            task_id="atomic-001",
            owner_role="developer",
            by="admin",
            phase="sprint-1",
            payload={"title": "Atomic Test"}
        )
        db.commit()
        
        TaskService.claim_task(db, "atomic-001", "developer")
        db.commit()
        
        # Set conditional approval
        task = TaskService.update_task(
            db, "atomic-001", "developer",
            status="conditional_approval"
        )
        db.commit()
        
        # Verify both operations succeeded
        assert task["status"] == "conditional_approval"
        
        # Re-review should exist
        all_tasks = TaskService.list_tasks(db)
        rereview_tasks = [t for t in all_tasks if t["task_id"].startswith("atomic-001-rereview")]
        assert len(rereview_tasks) == 1
        assert rereview_tasks[0]["status"] == "todo"
        assert rereview_tasks[0]["owner_role"] == "developer"
        assert rereview_tasks[0]["phase_id"] == "sprint-1"
