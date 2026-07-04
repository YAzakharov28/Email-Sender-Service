from typing import Annotated

from fastapi import Depends

from src.dependencies.database import AsyncDB
from src.repositories.users import UserRepository
from src.services.users import UserService


def get_user_serv(session: AsyncDB) -> UserService:
    return UserService(
        session=session,
        user_repo=UserRepository(session),
    )


UserServDep = Annotated[UserService, Depends(get_user_serv)]
