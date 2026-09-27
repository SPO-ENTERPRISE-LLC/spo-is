from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.auth import UserIdentities


class UserIdentityRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, identity_id: UUID) -> UserIdentities | None:
        return await self.session.get(UserIdentities, identity_id)

    async def get_by_users_id(self, user_id: UUID) -> list[UserIdentities]:
        statement = (
            select(UserIdentities)
            .where(UserIdentities.user_id == user_id)
            .order_by(UserIdentities.created_at.desc())
        )

        result = await self.session.scalars(statement)
        return list(result.all())

    async def get_by_provider_and_external_id(
        self,
        provider_id: int,
        external_id: str,
    ) -> UserIdentities | None:
        statement = select(UserIdentities).where(
            UserIdentities.provider_id == provider_id,
            UserIdentities.external_id == external_id,
        )

        result = await self.session.scalars(statement)
        return result.one_or_none()

    async def create(
        self,
        user_id: UUID,
        provider_id: int,
        external_id: str,
    ) -> UserIdentities:
        identity = UserIdentities(
            user_id=user_id,
            provider_id=provider_id,
            external_id=external_id,
        )
        self.session.add(identity)
        await self.session.flush()
        await self.session.refresh(identity)
        return identity

    async def revoke(self, identity_id: UUID) -> UserIdentities | None:
        identity = await self.get_by_id(identity_id)
        if identity is None:
            return None

        if identity.revoked_at is None:
            identity.revoked_at = datetime.now(timezone.utc)
            await self.session.flush()

        return identity
