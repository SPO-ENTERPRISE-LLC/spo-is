from pydantic import BaseModel, Field


class SessionProviderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)


class SessionProviderResponse(BaseModel):
    id: int
    name: str
