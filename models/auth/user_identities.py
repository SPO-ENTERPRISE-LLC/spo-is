from uuid import UUID, uuid4

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Uuid, UniqueConstraint

from .base import Base
from .types import create_at, revoked_at


class UserIdentities(Base):
    __tablename__ = "user_identities"

    __table_args__ = (
        UniqueConstraint(
            "provider_id",
            "external_id",
            name="uq_identity_provider_external_id",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    provider_id: Mapped[int] = mapped_column(
        ForeignKey("identity_providers.id"),
        nullable=False,
    )

    external_id: Mapped[str] = mapped_column(
        nullable=False,
    )

    created_at: Mapped[create_at]

    revoked_at: Mapped[revoked_at]
