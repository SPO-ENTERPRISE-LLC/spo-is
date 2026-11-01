from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.concurrency import run_in_threadpool

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.passwords import verify_password
from app.db.database import get_session
from app.models import UserSession

from app.repository.session_provider import SessionProviderRepository
from app.repository.session import UserSessionRepository
from app.repository.user import UserRepository

from app.schemas.session import (
    AuthSessionByCorporateIdCreate,
    AuthSessionCreate,
    AuthSessionLookupQuery,
    AuthSessionLookupResponse,
    UserSessionResponse,
)

router = APIRouter(prefix="/auth/sessions", tags=["auth sessions"])

DbSessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.post(
    "",
    response_model=UserSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_auth_session(
    payload: AuthSessionCreate,
    db_session: DbSessionDep,
) -> UserSession:
    user_repository = UserRepository(db_session)
    if isinstance(payload, AuthSessionByCorporateIdCreate):
        user = await user_repository.get_by_corporate_id(payload.corporate_id)
    else:
        user = await user_repository.get_by_login(payload.login)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    password_is_valid = await run_in_threadpool(
        verify_password,
        payload.password,
        user.password_hash,
    )
    if not password_is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    provider = await SessionProviderRepository(db_session).get_by_name(payload.provider)

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Identity provider not found",
        )

    session_repository = UserSessionRepository(db_session)
    active_session = await session_repository.get_active_by_provider_and_external_id(
        provider.id,
        payload.external_id,
    )
    if active_session is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Session already exists",
        )

    try:
        user_session = await session_repository.create(
            user_id=user.id,
            provider_id=provider.id,
            external_id=payload.external_id,
        )

        await db_session.commit()
    except IntegrityError as exc:
        await db_session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Session already exists",
        ) from exc

    return user_session

@router.get("/current", response_model=AuthSessionLookupResponse)
async def get_auth_session(
    query: Annotated[AuthSessionLookupQuery, Query()],
    db_session: DbSessionDep,
) -> AuthSessionLookupResponse:
    provider = await SessionProviderRepository(db_session).get_by_name(query.provider)

    if provider is None:
        raise HTTPException(status_code=404, detail="Session not found")

    user_session = await UserSessionRepository(
        db_session
    ).get_active_by_provider_and_external_id(
        provider.id,
        query.external_id,
    )
    if user_session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    user = await UserRepository(db_session).get_by_id(user_session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=404, detail="Session not found")

    return AuthSessionLookupResponse(
        user_id=user.id,
        session_id=user_session.id,
        corporate_id=user.corporate_id,
    )

@router.get("", response_model=list[UserSessionResponse])
async def get_list_auth_sessions(
    db_session: DbSessionDep,
) -> list[UserSession]:
    return await UserSessionRepository(db_session).get_all()

@router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_session(session_id: UUID, db_session: DbSessionDep) -> None:
    user_session = await UserSessionRepository(db_session).revoke(session_id)

    if user_session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    await db_session.commit()
