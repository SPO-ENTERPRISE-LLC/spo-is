from uuid import UUID, uuid4

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Uuid, true

from .base import Base
from .types import str_256, create_at, updated_at


class Users(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    corporate_id: Mapped[str_256 | None] = mapped_column(
        unique=True,
    )

    login: Mapped[str_256] = mapped_column(
        unique=True,
        nullable=False
    )

    password_hash: Mapped[str] = mapped_column(
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        nullable=False,
        default=True,
        server_default=true()
    )

    created_at: Mapped[create_at]

    updated_at: Mapped[updated_at]
