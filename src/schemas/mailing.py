from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.models.mailings import MailingStatus


class MailingCreate(BaseModel):
    title: str = Field(..., max_length=200, examples=["Акция «Черная Пятница»"])
    text_content: str = Field(..., examples=["Привет! Только сегодня скидки на все курсы..."])


class MailingSchema(BaseModel):
    id: int
    title: str
    text_content: str
    status: MailingStatus
    created_at: datetime
    author_id: int
    task_id: str

    model_config = ConfigDict(from_attributes=True)


class MailingSchemaExtended(MailingSchema):
    result: str
