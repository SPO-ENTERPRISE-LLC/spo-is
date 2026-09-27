from pydantic import BaseModel, ConfigDict, Field


class IdentityProviderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=256)


class IdentityProviderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
