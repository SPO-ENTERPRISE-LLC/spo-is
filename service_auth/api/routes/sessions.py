from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from service_auth.db.database import get_session
from service_auth.models import UserSession

from service_auth.repository.identity_provider import IdentityProviderRepository
from service_auth.repository.session import UserSessionRepository
from service_auth.repository.user import UserRepository

from service_auth.schemas.session import UserSessionCreate, UserSessionResponse

router = APIRouter(tags=["user sessions"])

DbSessionDep = Annotated[AsyncSession, Depends(get_session)]


@router.get(
    "/users/{user_id}/sessions",
    response_model=list[UserSessionResponse],
)
async def get_user_sessions(
    user_id: UUID,
    db_session: DbSessionDep,
) -> list[UserSession]:
    if await UserRepository(db_session).get_by_id(user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")

    return await UserSessionRepository(db_session).get_by_user_id(user_id)


@router.post(
    "/users/{user_id}/sessions",
    response_model=UserSessionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_user_session(
    user_id: UUID,
    payload: UserSessionCreate,
    db_session: DbSessionDep,
) -> UserSession:
    user = await UserRepository(db_session).get_by_id(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found",
        )

    provider = await IdentityProviderRepository(db_session).get_by_id(
        payload.provider_id
    )

    if provider is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Identity provider not found",
        )

    repository = UserSessionRepository(db_session)

    existing_session = await repository.get_active_by_provider_and_external_id(
        payload.provider_id,
        payload.external_id,
    )
    if existing_session is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Session already exists",
        )

    try:
        user_session = await repository.create(
            user_id=user_id,
            provider_id=payload.provider_id,
            external_id=payload.external_id,
        )
        await db_session.commit()

    except IntegrityError as exc:
        await db_session.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Session already exists",
        ) from exc

    return user_session

@router.delete(
    "/sessions/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def revoke_session(session_id: UUID, db_session: DbSessionDep) -> None:
    user_session = await UserSessionRepository(db_session).revoke(session_id)

    if user_session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    await db_session.commit()
