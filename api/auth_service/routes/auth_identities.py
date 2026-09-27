from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.concurrency import run_in_threadpool

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from api.auth_service.passwords import verify_password
from db.database import get_session
from models.auth import UserIdentities

from repository.auth.identity_providers import IdentityProviderRepository
from repository.auth.user_identities import UserIdentityRepository
from repository.auth.users import UserRepository

from schemas.auth.user_identities import (
    AuthIdentityByCorporateIdCreate,
    AuthIdentityCreate,
    AuthIdentityLookup,
    AuthIdentityLookupRead,
    UserIdentityRead,
)

router = APIRouter(prefix="/auth/identities", tags=["auth identities"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "",
    response_model=UserIdentityRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_auth_identity(
    payload: AuthIdentityCreate,
    session: SessionDep,
) -> UserIdentities:
    user_repository = UserRepository(session)
    if isinstance(payload, AuthIdentityByCorporateIdCreate):
        user = await user_repository.get_by_corporate_id(payload.corporate_id)
    else:
        user = await user_repository.get_by_login(payload.login)

    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    password_is_valid = await run_in_threadpool(
        verify_password,
        payload.password,
        user.password_hash,
    )
    if not password_is_valid:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    provider = await IdentityProviderRepository(session).get_by_name(payload.provider)
    if provider is None:
        raise HTTPException(status_code=404, detail="Identity provider not found")

    repository = UserIdentityRepository(session)
    if await repository.get_by_provider_and_external_id(
        provider.id,
        payload.external_id,
    ):
        raise HTTPException(status_code=409, detail="Identity already exists")

    try:
        identity = await repository.create(
            user_id=user.id,
            provider_id=provider.id,
            external_id=payload.external_id,
        )
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=409, detail="Identity already exists") from exc

    return identity


@router.get("", response_model=AuthIdentityLookupRead)
async def get_auth_identity(
    query: Annotated[AuthIdentityLookup, Query()],
    session: SessionDep,
) -> AuthIdentityLookupRead:
    provider = await IdentityProviderRepository(session).get_by_name(query.provider)

    if provider is None:
        raise HTTPException(status_code=404, detail="Identity not found")

    identity = await UserIdentityRepository(
        session
    ).get_by_provider_and_external_id(
        provider.id,
        query.external_id,
    )
    if identity is None or identity.revoked_at is not None:
        raise HTTPException(status_code=404, detail="Identity not found")

    user = await UserRepository(session).get_by_id(identity.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=404, detail="Identity not found")

    return AuthIdentityLookupRead(
        user_id=user.id,
        corporate_id=user.corporate_id,
    )


@router.delete(
    "/{identity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_auth_identity(identity_id: UUID, session: SessionDep) -> None:
    identity = await UserIdentityRepository(session).revoke(identity_id)

    if identity is None:
        raise HTTPException(status_code=404, detail="Identity not found")

    await session.commit()
