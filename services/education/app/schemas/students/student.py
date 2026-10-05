from pydantic import BaseModel, ConfigDict


class StudentCreate(BaseModel):
    group_id: int
    corporate_id: str
    name: str
    surname: str
    last_name: str | None = None


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    group_id: int
    corporate_id: str
    name: str
    surname: str
    last_name: str | None
