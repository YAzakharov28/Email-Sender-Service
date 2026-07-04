from typing import Any, Sequence

from celery.result import AsyncResult
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Mailing
from src.repositories.mailing import MailingRepository
from src.schemas.mailing import MailingSchema
from src.worker.celery_app import celery_app
from src.worker.tasks import send_email_task


class MailingService:
    def __init__(self, session: AsyncSession, mailing_repo: MailingRepository):
        self.session = session
        self.mailing_repo = mailing_repo

    async def create_mailing(self, title: str, text_content: str, author_id: int,) -> Mailing:
        new_mailing = await self.mailing_repo.create(title, text_content, author_id)
        await self.session.commit()

        send_email_task.apply_async(
            kwargs={"mailing_id": new_mailing.id},
            task_id=new_mailing.task_id
        )

        return new_mailing

    async def get_user_mailings(self, author_id: int) -> Sequence[Mailing]:
        return await self.mailing_repo.get_list(author_id)

    async def get_mailing_status(self, mailing_id: int, author_id: int) -> dict[str, Any]:
        mailing_db = await self.mailing_repo.get(mailing_id, author_id)
        if mailing_db is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Mailing not found",
            )

        mailing_dict = MailingSchema.model_validate(mailing_db).model_dump()
        mailing_dict["result"] = None

        if mailing_db.task_id:
            res = AsyncResult(mailing_db.task_id, app=celery_app)

            if res.ready():
                mailing_dict["result"] = str(res.result)
            else:
                mailing_dict["result"] = f"Task is currently {res.status}"

        return mailing_dict