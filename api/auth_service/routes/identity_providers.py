from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from db.database import get_session

from models.auth import IdentityProviders

from repository.auth.identity_providers import IdentityProviderRepository

from schemas.auth.identity_providers import (
    IdentityProviderCreate,
    IdentityProviderRead,
)

router = APIRouter(prefix="/identity-providers", tags=["identity providers"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[IdentityProviderRead])
async def get_identity_providers(session: SessionDep) -> list[IdentityProviders]:
    return await IdentityProviderRepository(session).get_all()


@router.post(
    "",
    response_model=IdentityProviderRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_identity_provider(
    payload: IdentityProviderCreate,
    session: SessionDep,
) -> IdentityProviders:
    repository = IdentityProviderRepository(session)

    if await repository.get_by_name(payload.name):
        raise HTTPException(status_code=409, detail="Identity provider already exists")

    try:
        provider = await repository.create(payload.name)
        await session.commit()

    except IntegrityError as exc:
        await session.rollback()

        raise HTTPException(
            status_code=409,
            detail="Identity provider already exists",
        ) from exc

    return provider
