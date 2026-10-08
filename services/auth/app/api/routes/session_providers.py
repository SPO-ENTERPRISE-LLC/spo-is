from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session

from app.models import SessionProvider

from app.repository.session_provider import SessionProviderRepository

from app.schemas.session_provider import (
    SessionProviderCreate,
    SessionProviderResponse,
)

router = APIRouter(prefix="/session-providers", tags=["identity providers"])

SessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get("", response_model=list[SessionProviderResponse])
async def get_identity_providers(session: SessionDep) -> list[SessionProvider]:
    return await SessionProviderRepository(session).get_all()


@router.post(
    "",
    response_model=SessionProviderResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_identity_provider(
    payload: SessionProviderCreate,
    session: SessionDep,
) -> SessionProvider:
    repository = SessionProviderRepository(session)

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
