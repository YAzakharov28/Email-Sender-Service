from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RecipientCreate(BaseModel):
    email: EmailStr = Field(..., examples=["client@example.com"])
    first_name: str | None = Field(None, examples=["John"])


class RecipientSchema(BaseModel):
    id: int
    email: EmailStr
    first_name: str | None
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)