from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer

from src.core.config import settings
from src.dependencies.database import AsyncDB, RefreshTokenRedis
from src.repositories.tokens import TokenRedisRepository
from src.repositories.users import UserRepository
from src.services.auth import AuthService


def get_auth_serv(
        session: AsyncDB,
        redis: RefreshTokenRedis,
) -> AuthService:
    return AuthService(
        user_repo=UserRepository(session),
        token_repo=TokenRedisRepository(redis=redis),
    )


class CookieOrBearerToken(HTTPBearer):
    def __init__(
            self,
            cookie_name: str,
            auto_error: bool = True,
    ):
        self.cookie_name = cookie_name
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> str:
        token = request.cookies.get(self.cookie_name)
        if token:
            return token

        credentials = await super().__call__(request)
        if credentials:
            return credentials.credentials

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing token",
            headers={"WWW-Authenticate": "Bearer"},
        )

AuthServDep = Annotated[AuthService, Depends(get_auth_serv)]

AccessTokenDep = Annotated[
    str,
    Depends(
        CookieOrBearerToken(cookie_name=settings.cookie.access_cookie_name),
    ),
]
RefreshTokenDep = Annotated[
    str,
    Depends(
        CookieOrBearerToken(cookie_name=settings.cookie.refresh_cookie_name),
    ),
]
