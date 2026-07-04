from typing import Annotated

from fastapi import Depends

from src.dependencies.database import AsyncDB
from src.repositories.recipients import RecipientRepository
from src.services.recipients import RecipientService


def get_recipient_serv(session: AsyncDB) -> RecipientService:
    return RecipientService(
        session=session,
        recipient_repo=RecipientRepository(session),
    )


RecipientServDep = Annotated[RecipientService, Depends(get_recipient_serv)]