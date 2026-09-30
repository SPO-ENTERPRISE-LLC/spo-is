from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from service_auth.db.database import get_session

from service_auth.models import IdentityProvider

from service_auth.repository.identity_provider import IdentityProviderRepository

from service_auth.schemas.identity_provider import (
    IdentityProviderCreate,
    IdentityProviderResponse,
)

router = APIRouter(prefix="/identity-providers", tags=["identity providers"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[IdentityProviderResponse])
async def get_identity_providers(session: SessionDep) -> list[IdentityProvider]:
    return await IdentityProviderRepository(session).get_all()


@router.post(
    "",
    response_model=IdentityProviderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_identity_provider(
    payload: IdentityProviderCreate,
    session: SessionDep,
) -> IdentityProvider:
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
