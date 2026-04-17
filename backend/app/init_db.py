from alembic import command
from alembic.config import Config
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import get_settings
from app.database import engine, Base

settings = get_settings()


def init_db():
    Base.metadata.create_all(bind=engine)
    print(f"Database initialized: {settings.DB_NAME}")


def drop_db():
    Base.metadata.drop_all(bind=engine)
    print(f"Database dropped: {settings.DB_NAME}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--drop", action="store_true", help="Drop all tables first")
    args = parser.parse_args()
    
    if args.drop:
        drop_db()
    init_db()
