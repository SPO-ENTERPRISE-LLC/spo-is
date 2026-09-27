from sqlalchemy import DateTime, func, String
from sqlalchemy.orm import mapped_column


from typing import Annotated
from datetime import datetime

str_256 = Annotated[str, mapped_column(String(256))]

create_at = Annotated[datetime, mapped_column(
    DateTime(timezone=True),
    server_default=func.now(),
    nullable=False,
)]
updated_at = Annotated[datetime, mapped_column(
    DateTime(timezone=True),
    server_default=func.now(),
    onupdate=func.now(),
)]
revoked_at = Annotated[datetime | None, mapped_column(
    DateTime(timezone=True),
    nullable=True,
)]
