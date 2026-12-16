from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class SubmittedTaskCreate(BaseModel):
    task_id: int
    student_id: int
    submitted_by_user_id: UUID
    submitted_via: str
    file_id: int


class SubmittedTaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    student_id: int
    submitted_by_user_id: UUID
    submitted_via: str
    file_id: int
    created_at: datetime
