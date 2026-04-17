from sqlalchemy.orm import Session
from sqlalchemy import select, text
from contextlib import contextmanager
from typing import Optional, Callable, Any
from datetime import datetime
import threading
import time
from functools import wraps

from app.models import TaskDB


class OptimisticLockError(Exception):
    """Raised when optimistic lock fails"""
    pass


class ConcurrencyControl:
    """Concurrency control mechanisms for task operations"""
    
    # In-memory locks for critical operations (per task)
    _task_locks = {}
    _global_lock = threading.RLock()
    
    @classmethod
    @contextmanager
    def task_lock(cls, task_id: str, timeout: float = 10.0):
        """Acquire a lock for a specific task"""
        with cls._global_lock:
            if task_id not in cls._task_locks:
                cls._task_locks[task_id] = threading.RLock()
            lock = cls._task_locks[task_id]
        
        acquired = lock.acquire(timeout=timeout)
        if not acquired:
            raise TimeoutError(f"Could not acquire lock for task {task_id}")
        
        try:
            yield
        finally:
            lock.release()
    
    @staticmethod
    def with_optimistic_lock(db: Session, task_id: str, expected_version: datetime) -> TaskDB:
        """Verify task hasn't been modified since expected version"""
        task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
        
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        if task.updated_at != expected_version:
            raise OptimisticLockError(
                f"Task {task_id} was modified by another process. "
                f"Expected version: {expected_version}, Current: {task.updated_at}"
            )
        
        return task
    
    @staticmethod
    def refresh_for_update(db: Session, task_id: str) -> Optional[TaskDB]:
        """Refresh task with SELECT FOR UPDATE to prevent race conditions"""
        result = db.execute(
            text("SELECT * FROM tasks WHERE task_id = :task_id FOR UPDATE"),
            {"task_id": task_id}
        )
        row = result.fetchone()
        
        if row:
            # Reconstruct task from row
            task = db.query(TaskDB).filter(TaskDB.task_id == task_id).first()
            db.refresh(task)
            return task
        return None


def transactional(db_func):
    """Decorator for transactional operations with automatic retry"""
    @wraps(db_func)
    def wrapper(*args, **kwargs):
        max_retries = 3
        retry_delay = 0.1
        
        for attempt in range(max_retries):
            try:
                return db_func(*args, **kwargs)
            except OptimisticLockError:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay * (2 ** attempt))
                    continue
                raise
            except Exception:
                raise
        
    return wrapper
