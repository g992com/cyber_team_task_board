from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from typing import Generator
import threading

Base = declarative_base()

def get_engine(database_url: str = None):
    from app.config import get_settings
    settings = get_settings()
    url = database_url or settings.DATABASE_URL
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=3600,
        echo=False
    )

engine = None
SessionLocal = None

def init_engine():
    global engine, SessionLocal
    if engine is None:
        engine = get_engine()
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

init_engine()

_local = threading.local()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_thread_local_db() -> Session:
    if not hasattr(_local, 'session'):
        _local.session = SessionLocal()
    return _local.session
