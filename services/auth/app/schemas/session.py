from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class UserSessionCreate(BaseModel):
    provider: str = Field(min_length=1, max_length=256)
    external_id: str = Field(min_length=1)


class UserSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    provider_id: int
    external_id: str
    created_at: datetime
    revoked_at: datetime | None


class AuthSessionCreateBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    password: str = Field(min_length=1)
    provider: str = Field(min_length=1, max_length=256)
    external_id: str = Field(min_length=1)


class AuthSessionByLoginCreate(AuthSessionCreateBase):
    login: str = Field(min_length=1, max_length=256)


class AuthSessionByCorporateIdCreate(AuthSessionCreateBase):
    corporate_id: str = Field(min_length=1, max_length=256)


AuthSessionCreate = AuthSessionByLoginCreate | AuthSessionByCorporateIdCreate


class AuthSessionLookupQuery(BaseModel):
    provider: str = Field(min_length=1, max_length=256)
    external_id: str = Field(min_length=1)


class AuthSessionLookupResponse(BaseModel):
    user_id: UUID
    session_id: UUID
    corporate_id: str | None
