from datetime import datetime

from pydantic import AliasPath, BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    work_id: int
    group_id: int
    starts_at: datetime | None = None
    ends_at: datetime | None = None


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    work_name: str = Field(validation_alias=AliasPath("work", "title"))
    work_id: int
    group_id: int
    created_at: datetime
    starts_at: datetime | None
    ends_at: datetime | None
