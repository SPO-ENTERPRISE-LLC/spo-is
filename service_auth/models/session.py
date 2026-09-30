from uuid import UUID, uuid4

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Uuid, UniqueConstraint

from .base import Base
from .types import create_at, revoked_at


class UserSession(Base):
    __tablename__ = "sessions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "provider_id",
            "external_id",
            name="uq_session_user_provider_external_id",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
    )

    provider_id: Mapped[int] = mapped_column(
        ForeignKey("identity_providers.id"),
    )

    external_id: Mapped[str]

    created_at: Mapped[create_at]

    revoked_at: Mapped[revoked_at]
