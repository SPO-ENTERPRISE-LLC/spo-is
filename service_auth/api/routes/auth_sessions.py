from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.concurrency import run_in_threadpool

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from service_auth.services.passwords import verify_password
from service_auth.db.database import get_session
from service_auth.models import UserSession

from service_auth.repository.identity_provider import IdentityProviderRepository
from service_auth.repository.session import UserSessionRepository
from service_auth.repository.user import UserRepository

from service_auth.schemas.session import (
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

    provider_repository = IdentityProviderRepository(db_session)
    provider = await provider_repository.get_by_name(payload.provider)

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

    existing_session = await session_repository.get_by_user_provider_and_external_id(
        user.id,
        provider.id,
        payload.external_id,
    )

    try:
        if existing_session is not None:
            user_session = await session_repository.restore(existing_session)

        else:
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

@router.get("", response_model=AuthSessionLookupResponse)
async def get_auth_session(
    query: Annotated[AuthSessionLookupQuery, Query()],
    db_session: DbSessionDep,
) -> AuthSessionLookupResponse:
    provider = await IdentityProviderRepository(db_session).get_by_name(query.provider)

    if provider is None:
        raise HTTPException(status_code=404, detail="Session not found")

    user_session = await UserSessionRepository(
        db_session
    ).get_active_by_provider_and_external_id(
        provider.id,
        query.external_id,
    )
    if user_session is None or user_session.revoked_at is not None:
        raise HTTPException(status_code=404, detail="Session not found")

    user = await UserRepository(db_session).get_by_id(user_session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=404, detail="Session not found")

    return AuthSessionLookupResponse(
        user_id=user.id,
        session_id=user_session.id,
        corporate_id=user.corporate_id,
    )
