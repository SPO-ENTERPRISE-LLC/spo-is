from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    login: str = Field(min_length=1, max_length=256)
    password: str = Field(min_length=1)
    corporate_id: str | None = Field(default=None, max_length=256)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    corporate_id: str | None
    login: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
