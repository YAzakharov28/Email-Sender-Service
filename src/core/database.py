from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from redis.asyncio import Redis
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker

from src.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    engine = create_async_engine(url=settings.postgres.async_url, echo=False)
    session_local = async_sessionmaker(bind=engine, expire_on_commit=False)
    redis_refresh_token = Redis.from_url(
        url=settings.redis.refresh_token_url,
        decode_responses=True,
        encoding="utf-8",
    )

    app.state.engine = engine
    app.state.session_local = session_local
    app.state.redis_refresh_token = redis_refresh_token

    yield

    await app.state.engine.dispose()
    await app.state.redis_refresh_token.close()


async def get_async_session(request: Request) -> AsyncGenerator[AsyncSession, None]:
    session_local: async_sessionmaker[AsyncSession] = request.app.state.session_local
    async with session_local() as session:
        try:
            yield session
        except SQLAlchemyError:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_refresh_token_redis(request: Request) -> Redis:
    redis_refresh_token: Redis = request.app.state.redis_refresh_token
    return redis_refresh_token


sync_engine = create_engine(settings.postgres.sync_url, echo=False)
SessionLocalSync = sessionmaker(bind=sync_engine, expire_on_commit=False)