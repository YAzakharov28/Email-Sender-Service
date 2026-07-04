from typing import Sequence

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Recipient
from src.repositories.recipients import RecipientRepository


class RecipientService:
    def __init__(self, session: AsyncSession, recipient_repo: RecipientRepository):
        self.session = session
        self.recipient_repo = recipient_repo

    async def add_recipient(
            self, email: str, first_name: str | None, owner_id: int
    ) -> Recipient:
        recipient_id = await self.recipient_repo.get_by_email(email, owner_id)
        if recipient_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recipient already exists",
            )

        new_recipient = await self.recipient_repo.create(email, first_name, owner_id)
        await self.session.commit()
        return new_recipient

    async def get_recipients(self, owner_id: int) -> Sequence[Recipient]:
        return await self.recipient_repo.get_list(owner_id)

    async def get_recipient(self, recipient_id: int, owner_id: int) -> Recipient:
        recipient_db = await self.recipient_repo.get_by_id(recipient_id, owner_id)
        if recipient_db is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Recipient not found",
            )
        return recipient_db
