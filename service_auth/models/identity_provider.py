from sqlalchemy.orm import Mapped, mapped_column

from .base import Base
from .types import str_256

class IdentityProvider(Base):
    __tablename__ = "identity_providers"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    name: Mapped[str_256] = mapped_column(
        unique=True,
    )
