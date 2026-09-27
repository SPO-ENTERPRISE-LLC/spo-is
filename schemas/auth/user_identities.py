from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UserIdentityCreate(BaseModel):
    provider_id: int = Field(gt=0)
    external_id: str = Field(min_length=1)


class UserIdentityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    provider_id: int
    external_id: str
    created_at: datetime
    revoked_at: datetime | None


class AuthIdentityCreateBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    password: str = Field(min_length=1)
    provider: str = Field(min_length=1, max_length=256)
    external_id: str = Field(min_length=1)


class AuthIdentityByLoginCreate(AuthIdentityCreateBase):
    login: str = Field(min_length=1, max_length=256)


class AuthIdentityByCorporateIdCreate(AuthIdentityCreateBase):
    corporate_id: str = Field(min_length=1, max_length=256)


AuthIdentityCreate = AuthIdentityByLoginCreate | AuthIdentityByCorporateIdCreate


class AuthIdentityLookup(BaseModel):
    provider: str = Field(min_length=1, max_length=256)
    external_id: str = Field(min_length=1)


class AuthIdentityLookupRead(BaseModel):
    user_id: UUID
    corporate_id: str | None
