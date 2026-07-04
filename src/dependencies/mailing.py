from typing import Annotated

from fastapi import Depends

from src.dependencies.database import AsyncDB
from src.repositories.mailing import MailingRepository
from src.services.mailing import MailingService


def get_mailing_serv(session: AsyncDB) -> MailingService:
    return MailingService(
        session=session,
        mailing_repo=MailingRepository(session)
    )


MailingServDep = Annotated[MailingService, Depends(get_mailing_serv)]
