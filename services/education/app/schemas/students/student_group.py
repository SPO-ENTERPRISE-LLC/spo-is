from pydantic import BaseModel, ConfigDict


class StudentGroupCreate(BaseModel):
    name: str


class StudentGroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
