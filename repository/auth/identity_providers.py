from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models.auth import IdentityProviders


class IdentityProviderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, provider_id: int) -> IdentityProviders | None:
        return await self.session.get(IdentityProviders, provider_id)

    async def get_by_name(self, name: str) -> IdentityProviders | None:
        statement = select(IdentityProviders).where(IdentityProviders.name == name)

        result = await self.session.scalars(statement)

        return result.one_or_none()

    async def get_all(self) -> list[IdentityProviders]:
        statement = select(IdentityProviders).order_by(IdentityProviders.id)

        result = await self.session.scalars(statement)

        return list(result.all())

    async def create(self, name: str) -> IdentityProviders:
        provider = IdentityProviders(name=name)
        self.session.add(provider)

        await self.session.flush()

        return provider
