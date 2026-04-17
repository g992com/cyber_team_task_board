import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import create_engine, text
from app.core.config import get_settings
from app.core.database import Base
from app.models import Task, AuditLog

settings = get_settings()


def init_database():
    print("Creating database if not exists...")
    root_uri = f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}@{settings.MYSQL_SERVER}:{settings.MYSQL_PORT}/mysql"
    root_engine = create_engine(root_uri)
    
    with root_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {settings.MYSQL_DB} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
        conn.commit()
    print(f"Database {settings.MYSQL_DB} created or already exists.")

    print("Creating tables...")
    engine = create_engine(settings.DATABASE_URI)
    Base.metadata.create_all(bind=engine)
    print("All tables created successfully!")


if __name__ == "__main__":
    init_database()
