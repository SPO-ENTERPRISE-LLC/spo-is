from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_session
from models.auth import UserIdentities

from repository.auth.identity_providers import IdentityProviderRepository
from repository.auth.user_identities import UserIdentityRepository
from repository.auth.users import UserRepository

from schemas.auth.user_identities import UserIdentityCreate, UserIdentityRead

router = APIRouter(tags=["user identities"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get(
    "/users/{user_id}/identities",
    response_model=list[UserIdentityRead],
)
async def get_user_identities(
    user_id: UUID,
    session: SessionDep,
) -> list[UserIdentities]:
    if await UserRepository(session).get_by_id(user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    return await UserIdentityRepository(session).get_by_users_id(user_id)


@router.post(
    "/users/{user_id}/identities",
    response_model=UserIdentityRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_user_identity(
    user_id: UUID,
    payload: UserIdentityCreate,
    session: SessionDep,
) -> UserIdentities:
    if await UserRepository(session).get_by_id(user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    if await IdentityProviderRepository(session).get_by_id(payload.provider_id) is None:
        raise HTTPException(status_code=404, detail="Identity provider not found")

    repository = UserIdentityRepository(session)

    if await repository.get_by_provider_and_external_id(
        payload.provider_id,
        payload.external_id,
    ):
        raise HTTPException(status_code=409, detail="Identity already exists")

    try:
        identity = await repository.create(
            user_id=user_id,
            provider_id=payload.provider_id,
            external_id=payload.external_id,
        )
        await session.commit()

    except IntegrityError as exc:

        await session.rollback()
        raise HTTPException(status_code=409, detail="Identity already exists") from exc

    return identity


@router.delete(
    "/identities/{identity_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_identity(identity_id: UUID, session: SessionDep) -> None:
    identity = await UserIdentityRepository(session).revoke(identity_id)

    if identity is None:
        raise HTTPException(status_code=404, detail="Identity not found")

    await session.commit()
