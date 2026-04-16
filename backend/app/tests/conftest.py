import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from ..core.database import Base
from ..core.config import get_settings

settings = get_settings()


@pytest.fixture(scope="function")
def db():
    test_db_name = "taskboard_test"
    
    root_uri = f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}@{settings.MYSQL_SERVER}:{settings.MYSQL_PORT}/mysql"
    root_engine = create_engine(root_uri)
    
    with root_engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS {test_db_name}"))
        conn.execute(text(f"CREATE DATABASE {test_db_name} CHARACTER SET utf8mb4"))
        conn.commit()
    
    test_uri = f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}@{settings.MYSQL_SERVER}:{settings.MYSQL_PORT}/{test_db_name}"
    engine = create_engine(test_uri)
    Base.metadata.create_all(bind=engine)
    
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    yield session
    
    session.close()
