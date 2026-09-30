from pydantic import BaseModel, Field


class IdentityProviderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)


class IdentityProviderResponse(BaseModel):
    id: int
    name: str
