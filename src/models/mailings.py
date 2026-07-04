import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SQLAEnum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import IntPrimaryKeyMixin, TimeStampMixin

if TYPE_CHECKING:
    from .users import User


class MailingStatus(str, enum.Enum):
    CREATED = "created"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Mailing(
    IntPrimaryKeyMixin,
    TimeStampMixin,
    Base,
):
    title: Mapped[str] = mapped_column(String(200))
    text_content: Mapped[str] = mapped_column(Text)
    status: Mapped[MailingStatus] = mapped_column(
        SQLAEnum(MailingStatus),
        default=MailingStatus.CREATED,
    )
    task_id: Mapped[str] = mapped_column(String(36), default=lambda: str(uuid.uuid4()))

    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    author: Mapped["User"] = relationship(
        back_populates="mailings",
        lazy="selectin",
    )
