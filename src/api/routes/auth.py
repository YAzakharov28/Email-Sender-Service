from fastapi import APIRouter, Depends, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from src.core.config import settings
from src.dependencies.auth import AuthServDep, RefreshTokenDep
from src.schemas.tokens import TokenSchema

router = APIRouter(prefix="/auth", tags=["Auth"])


def _set_token_cookies(
    response: Response,
    access_token: str,
    refresh_token: str,
) -> None:
    response.set_cookie(
        key=settings.cookie.access_cookie_name,
        value=access_token,
        httponly=False,
        secure=settings.cookie.token_cookie_secure,
        samesite="lax",
        max_age=settings.jwt.access_token_expire_minutes * 60,
        domain=settings.cookie.token_cookie_domain,
        path="/",
    )
    response.set_cookie(
        key=settings.cookie.refresh_cookie_name,
        value=refresh_token,
        httponly=False,
        secure=settings.cookie.token_cookie_secure,
        samesite="lax",
        max_age=settings.jwt.refresh_token_expire_days * 24 * 3600,
        domain=settings.cookie.token_cookie_domain,
        path="/",
    )


def _delete_token_cookies(response: Response) -> None:
    response.delete_cookie(
        key=settings.cookie.access_cookie_name,
        httponly=False,
        secure=settings.cookie.token_cookie_secure,
        samesite="lax",
        domain=settings.cookie.token_cookie_domain,
        path="/",
    )
    response.delete_cookie(
        key=settings.cookie.refresh_cookie_name,
        httponly=False,
        secure=settings.cookie.token_cookie_secure,
        samesite="lax",
        domain=settings.cookie.token_cookie_domain,
        path="/",
    )


@router.post("/login", response_model=TokenSchema)
async def login(
    response: Response,
    auth_serv: AuthServDep,
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    token_pair = await auth_serv.login(
        email=form_data.username,
        password=form_data.password,
    )
    _set_token_cookies(
        response,
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token,
    )
    return token_pair


@router.post("/refresh", response_model=TokenSchema)
async def refresh(
    response: Response,
    auth_serv: AuthServDep,
    refresh_token: RefreshTokenDep,
):
    token_pair = await auth_serv.refresh(refresh_token)
    _set_token_cookies(
        response,
        access_token=token_pair.access_token,
        refresh_token=token_pair.refresh_token,
    )
    return token_pair


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    auth_serv: AuthServDep,
    refresh_token: RefreshTokenDep,
):
    await auth_serv.logout(refresh_token)
    _delete_token_cookies(response)
