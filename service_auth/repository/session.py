from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from service_auth.models import UserSession


class UserSessionRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def get_by_id(self, session_id: UUID) -> UserSession | None:
        return await self.db_session.get(UserSession, session_id)

    async def get_by_user_id(self, user_id: UUID) -> list[UserSession]:
        return list(
            (
                await self.db_session.scalars(
                    select(UserSession)
                    .where(UserSession.user_id == user_id)
                    .order_by(UserSession.created_at.desc())
                )
            ).all()
        )

    async def get_active_by_provider_and_external_id(
        self,
        provider_id: int,
        external_id: str,
    ) -> UserSession | None:
        return (
            await self.db_session.scalars(
                select(UserSession).where(
                    UserSession.provider_id == provider_id,
                    UserSession.external_id == external_id,
                    UserSession.revoked_at.is_(None),
                )
            )
        ).one_or_none()

    async def get_by_user_provider_and_external_id(
        self,
        user_id: UUID,
        provider_id: int,
        external_id: str,
    ) -> UserSession | None:
        return (
            await self.db_session.scalars(
                select(UserSession).where(
                    UserSession.user_id == user_id,
                    UserSession.provider_id == provider_id,
                    UserSession.external_id == external_id,
                )
            )
        ).one_or_none()

    async def create(
        self,
        user_id: UUID,
        provider_id: int,
        external_id: str,
    ) -> UserSession:
        user_session = UserSession(
            user_id=user_id,
            provider_id=provider_id,
            external_id=external_id,
        )

        self.db_session.add(user_session)

        await self.db_session.flush()
        await self.db_session.refresh(user_session)

        return user_session

    async def revoke(self, session_id: UUID) -> UserSession | None:
        user_session = await self.get_by_id(session_id)

        if user_session is not None and user_session.revoked_at is None:
            user_session.revoked_at = datetime.now(timezone.utc)
            await self.db_session.flush()

        return user_session

    async def restore(self, user_session: UserSession) -> UserSession:
        user_session.revoked_at = None
        await self.db_session.flush()

        return user_session
