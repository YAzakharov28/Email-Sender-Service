from typing import Annotated

from fastapi import Depends
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_async_session, get_refresh_token_redis

AsyncDB = Annotated[AsyncSession, Depends(get_async_session)]
RefreshTokenRedis = Annotated[Redis, Depends(get_refresh_token_redis)]
