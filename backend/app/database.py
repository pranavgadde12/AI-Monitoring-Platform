from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from redis import asyncio as aioredis
from app.config import get_settings

settings = get_settings()

# PostgreSQL
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Redis for caching
async def get_redis():
    redis = await aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return redis
