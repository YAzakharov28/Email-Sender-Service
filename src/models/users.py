from typing import TYPE_CHECKING

from sqlalchemy import String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base
from src.models.mixins import IntPrimaryKeyMixin, TimeStampMixin

if TYPE_CHECKING:
    from .mailings import Mailing
    from .recipients import Recipient


class User(
    IntPrimaryKeyMixin,
    TimeStampMixin,
    Base,
):
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(server_default=true())

    mailings: Mapped[list["Mailing"]] = relationship(
        back_populates="author",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    recipients: Mapped[list["Recipient"]] = relationship(
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
