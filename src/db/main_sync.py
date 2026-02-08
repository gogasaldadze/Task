from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config import Config

# Convert async URL sync URL for Celery worker
SYNC_DATABASE_URL = Config.DATABASE_URL.replace("+asyncpg", "")

engine_sync = create_engine(
    SYNC_DATABASE_URL,
    echo=True,
    pool_pre_ping=True,
)

SessionLocalSync = sessionmaker(
    bind=engine_sync,
    autoflush=False,
    autocommit=False,
)
