from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Recipient


class RecipientRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, email: str, first_name: str | None, owner_id: int) -> Recipient:
        new_recipient = Recipient(
            email=email,
            owner_id=owner_id
        )
        if first_name:
            new_recipient.first_name = first_name
        self.session.add(new_recipient)
        return new_recipient

    async def get_by_email(
        self,
        email: str,
        owner_id: int,
    ) -> Recipient | None:
        stmt = select(Recipient).where(
            Recipient.email == email,
            Recipient.owner_id == owner_id,
        )
        recipient_db = await self.session.scalar(stmt)
        return recipient_db

    async def get_by_id(
        self,
        recipient_id: int,
        owner_id: int,
    ) -> Recipient | None:
        stmt = select(Recipient).where(
            Recipient.id == recipient_id,
            Recipient.owner_id == owner_id,
        )
        recipient_db = await self.session.scalar(stmt)
        return recipient_db

    async def get_list(self, owner_id: int) -> Sequence[Recipient]:
        stmt = select(Recipient).where(Recipient.owner_id == owner_id)
        recipients = await self.session.scalars(stmt)
        return recipients.all()