from typing import Annotated

from fastapi import Depends

from src.dependencies.auth import AccessTokenDep, AuthServDep
from src.models import User


async def get_current_user(
    access_token: AccessTokenDep,
    auth_serv: AuthServDep,
) -> User:
    user_db = await auth_serv.get_current_user(access_token)
    return user_db


CurrentUserDep = Annotated[User, Depends(get_current_user)]
