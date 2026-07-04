from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Mailing


class MailingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, title: str, text_content: str, author_id: int) -> Mailing:
        new_mailing = Mailing(
            title=title,
            text_content=text_content,
            author_id=author_id,
        )
        self.session.add(new_mailing)
        return new_mailing

    async def get_list(self, author_id: int) -> Sequence[Mailing]:
        stmt = select(Mailing).where(Mailing.author_id == author_id)
        mailings = await self.session.scalars(stmt)
        return mailings.all()

    async def get(self, mailing_id: int, author_id: int) -> Mailing | None:
        stmt = select(Mailing).where(
            Mailing.author_id == author_id,
            Mailing.id == mailing_id,
        )
        mailing_db = await self.session.scalar(stmt)
        return mailing_db
