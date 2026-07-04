from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import IntPrimaryKeyMixin, TimeStampMixin

if TYPE_CHECKING:
    from .users import User


class Recipient(
    IntPrimaryKeyMixin,
    TimeStampMixin,
    Base,
):
    email: Mapped[str] = mapped_column(String(150), index=True)
    first_name: Mapped[str | None] = mapped_column(String(150))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    owner: Mapped["User"] = relationship(
        back_populates="recipients",
        lazy="selectin",
    )

    __table_args__ = (
        UniqueConstraint(
            "email",
            "owner_id",
        ),
    )
