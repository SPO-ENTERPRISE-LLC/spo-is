from pydantic import BaseModel, ConfigDict


class WorkCreate(BaseModel):
    subject_id: int
    title: str
    description: str | None = None
    file_id: int | None = None


class WorkOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    subject_id: int
    title: str
    description: str | None
    file_id: int | None
